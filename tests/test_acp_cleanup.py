"""Warm transport uses independent ACP sessions and denies client capabilities."""

# pytest assertions express the contract under test, not application validation.
# ruff: noqa: S101

import json
import textwrap

from sayso import cleanup, model_names
from sayso.cleanup import AgyCleaner


def acp_cli(tmp_path, prompt_code="", new_code=""):
    trace = tmp_path / "trace.jsonl"
    script = tmp_path / "agy"
    source = """
import json,sys,uuid,pathlib,os
trace=pathlib.Path(TRACE)
with trace.open('a') as f:
 f.write(json.dumps({'started':True,'cwd':os.getcwd(),'pid':os.getpid()})+'\\n')
def send(value):
 print(json.dumps(value),flush=True)
def reply(identifier,value):
 send({'jsonrpc':'2.0','id':identifier,'result':value})
def prompt(params,identifier):
 PROMPT_CODE
 send({'jsonrpc':'2.0','method':'session/update','params':{
  'sessionId':params['sessionId'],'update':{'sessionUpdate':'agent_message_chunk',
  'content':{'type':'text','text':'Corrected text.'}}}})
 reply(identifier,{'stopReason':'end_turn'})
for raw in sys.stdin:
 message=json.loads(raw)
 method=message.get('method')
 params=message.get('params',{})
 identifier=message.get('id')
 with trace.open('a') as f:
  f.write(json.dumps({'method':method,'sessionId':params.get('sessionId'),
  'value':params.get('value')})+'\\n')
 if method=='initialize':reply(identifier,{'protocolVersion':1})
 elif method=='session/new':
  NEW_CODE
  reply(identifier,{'sessionId':str(uuid.uuid4())})
 elif method=='session/set_config_option':
  family,_,effort=params.get('value','').rpartition('-')
  reply(identifier,{'configOptions':[{'id':'model','currentValue':family},
  {'id':'thought_level','currentValue':effort}]})
 elif method=='session/prompt':prompt(params,identifier)
 elif method=='session/close':reply(identifier,{})
 else:reply(identifier,{})
"""
    source = textwrap.dedent(source).replace("TRACE", repr(str(trace)))
    source = source.replace(" PROMPT_CODE", textwrap.indent(prompt_code or "pass", " "))
    source = source.replace("  NEW_CODE", textwrap.indent(new_code or "pass", "  "))
    script.write_text("#!/usr/bin/env python3\n" + source)
    script.chmod(0o700)
    return str(script), trace


def test_warm_process_creates_fresh_session_for_each_passage(tmp_path):
    command, trace = acp_cli(tmp_path)
    cleaner = AgyCleaner(command=command, timeout=1)
    try:
        assert cleaner.clean("first passage") == "Corrected text."
        assert cleaner.clean("second passage") == "Corrected text."
        events = [json.loads(line) for line in trace.read_text().splitlines()]
        assert sum(event.get("started", False) for event in events) == 1
        prompts = [event for event in events if event.get("method") == "session/prompt"]
        assert len(prompts) == 2
        assert prompts[0]["sessionId"] != prompts[1]["sessionId"]
    finally:
        cleaner.cancel()


def test_a_changed_model_replaces_the_warm_session(tmp_path):
    command, trace = acp_cli(tmp_path)
    cleaner = AgyCleaner(command=command, timeout=1)
    try:
        assert cleaner.clean("first") == "Corrected text."
        model_names.save({"Gemini": "gemini-9-high"})
        assert cleaner.clean("second") == "Corrected text."
        events = [json.loads(line) for line in trace.read_text().splitlines()]
        used = {}
        for event in events:
            if event.get("method") == "session/set_config_option":
                used[event["sessionId"]] = event["value"]
        prompted = [
            used[e["sessionId"]] for e in events if e.get("method") == "session/prompt"
        ]
        assert prompted == [model_names.DEFAULTS["Gemini"][1], "gemini-9-high"]
    finally:
        cleaner.cancel()


def test_closed_session_records_are_bounded_by_server_rotation(tmp_path, monkeypatch):
    monkeypatch.setattr(cleanup, "MAX_SESSIONS", 2)
    command, trace = acp_cli(tmp_path)
    cleaner = AgyCleaner(command=command, timeout=1)
    try:
        for text in ("first", "second", "third"):
            assert cleaner.clean(text) == "Corrected text."
        events = [json.loads(line) for line in trace.read_text().splitlines()]
        assert sum(event.get("started", False) for event in events) == 2
    finally:
        cleaner.cancel()


def test_unrelated_session_chunks_cannot_change_the_result(tmp_path):
    body = (
        "send({'jsonrpc':'2.0','method':'session/update','params':"
        "{'sessionId':'some-other-session','update':{'sessionUpdate':'agent_message_chunk',"
        "'content':{'type':'text','text':'unrelated'}}}})"
    )
    command, _trace = acp_cli(tmp_path, body)
    cleaner = AgyCleaner(command=command, timeout=1)
    try:
        assert cleaner.clean("hello") == "Corrected text."
    finally:
        cleaner.cancel()


def test_mode_switch_restarts_agy_with_mode_profile_and_keeps_same_mode_warm(
    tmp_path, monkeypatch
):
    from sayso.prompt_command import PROMPT_INSTRUCTIONS
    from sayso.voice_command import CLEANUP, PROMPT

    names_file = tmp_path / "names.txt"
    monkeypatch.setattr("sayso.names.NAMES_FILE", str(names_file))

    captured = tmp_path / "captured.jsonl"
    body = (
        f"pathlib.Path({str(captured)!r}).open('a').write(json.dumps({{"
        "'pid': os.getpid(), "
        "'profile': (pathlib.Path(os.getcwd()) / "
        "'.agents/agents/cleanup.md').read_text(), "
        "'prompt': params['prompt'][0]['text']"
        "}) + '\\n')"
    )
    command, trace = acp_cli(tmp_path, body)
    cleaner = AgyCleaner(command=command, timeout=2)
    try:
        assert cleaner.clean("hello", "field ctx", mode=CLEANUP) == "Corrected text."
        assert (
            cleaner.clean("explain TCP", "field ctx", mode=PROMPT) == "Corrected text."
        )
        assert (
            cleaner.clean("second prompt", "field ctx", mode=PROMPT)
            == "Corrected text."
        )
        assert cleaner.clean("back", "field ctx", mode=CLEANUP) == "Corrected text."

        records = [json.loads(line) for line in captured.read_text().splitlines()]
        assert len(records) == 4
        # Cleanup -> Prompt restarts; Prompt -> Prompt stays warm;
        # Prompt -> Cleanup restarts.
        assert records[0]["pid"] != records[1]["pid"]
        assert records[1]["pid"] == records[2]["pid"]
        assert records[2]["pid"] != records[3]["pid"]

        assert "Text-only proofreading" in records[0]["profile"]
        assert "field ctx" in records[0]["prompt"]

        assert "Text-only question answering" in records[1]["profile"]
        assert PROMPT_INSTRUCTIONS in records[1]["profile"]
        assert records[1]["prompt"] == "User prompt:\nexplain TCP"
        assert "field ctx" not in records[1]["prompt"]

        assert "Text-only proofreading" in records[3]["profile"]

        events = [json.loads(line) for line in trace.read_text().splitlines()]
        assert sum(event.get("started", False) for event in events) == 3
    finally:
        cleaner.cancel()


def test_reset_clears_profile_and_invalid_inputs_do_not_touch_warm_agy(
    tmp_path, monkeypatch
):
    import pytest

    from sayso.cleanup import CleanupError
    from sayso.voice_command import PROMPT

    names_file = tmp_path / "names.txt"
    monkeypatch.setattr("sayso.names.NAMES_FILE", str(names_file))

    command, trace = acp_cli(tmp_path)
    cleaner = AgyCleaner(command=command, timeout=2)
    try:
        assert cleaner.clean("hello") == "Corrected text."
        assert cleaner._profile != ""

        names_file.mkdir()  # invalid names.txt must fail before touching warm process
        with pytest.raises(CleanupError, match=r"names\.txt cannot be read"):
            cleaner.clean("explain TCP", mode=PROMPT)
        with pytest.raises(ValueError, match="Unknown mode"):
            cleaner.clean("hello", mode="bad")

        events = [json.loads(line) for line in trace.read_text().splitlines()]
        assert sum(event.get("started", False) for event in events) == 1

        cleaner._reset()
        assert cleaner._profile == ""
    finally:
        cleaner.cancel()
