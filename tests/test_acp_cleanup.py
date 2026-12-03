"""Warm transport uses independent ACP sessions and denies client capabilities."""

# pytest assertions express the contract under test, not application validation.
# ruff: noqa: S101

import json
import textwrap

from nerd_dock import cleanup
from nerd_dock.cleanup import AgyCleaner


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
  f.write(json.dumps({'method':method,'sessionId':params.get('sessionId')})+'\\n')
 if method=='initialize':reply(identifier,{'protocolVersion':1})
 elif method=='session/new':
  NEW_CODE
  reply(identifier,{'sessionId':str(uuid.uuid4())})
 elif method=='session/set_config_option':
  reply(identifier,{'configOptions':[{'id':'model','currentValue':'gemini-4-hydrogen'},
  {'id':'thought_level','currentValue':'low'}]})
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
