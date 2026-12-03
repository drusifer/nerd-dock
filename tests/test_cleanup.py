"""Cleanup contracts against an actual small ACP subprocess; network is opt-in."""

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

import json
import os
import threading
import time
from pathlib import Path
from unittest.mock import patch

import pytest

from nerd_dock.cleanup import (
    MAX_INPUT_CHARS,
    MAX_OUTPUT_CHARS,
    AgyCleaner,
    CleanupError,
)
from tests.fakes import wait_for
from tests.test_acp_cleanup import acp_cli


@pytest.fixture
def cleaners():
    active = []

    def create(*args, **kwargs):
        cleaner = AgyCleaner(*args, **kwargs)
        active.append(cleaner)
        return cleaner

    yield create
    for cleaner in active:
        cleaner.cancel()


def test_cleanup_uses_stdin_not_shell_and_discards_cli_diagnostics(tmp_path, cleaners):
    command, _trace = acp_cli(
        tmp_path,
        "assert '$(touch' not in ' '.join(sys.argv)\n"
        "assert '$(touch sentinel)' in params['prompt'][0]['text']\n"
        "settings=json.loads(sys.argv[sys.argv.index('--settings')+1])\n"
        "assert 'command(*)' in settings['permissions']['deny']\n"
        "assert 'unsandboxed(*)' in settings['permissions']['deny']\n"
        "print('private diagnostic',file=sys.stderr)\n",
    )
    cleaner = cleaners(command=command)
    assert cleaner.available
    assert cleaner.clean("say $(touch sentinel)") == "Corrected text."
    assert not (tmp_path / "sentinel").exists()


@pytest.mark.parametrize(
    "body",
    [
        "send({'jsonrpc':'2.0','id':identifier,'error':"
        "{'code':-1,'message':'private text'}})\nreturn",
        "reply(identifier,None)\nreturn",
        "reply(identifier,{'stopReason':'max_tokens'})\nreturn",
        "reply(identifier,{'stopReason':'end_turn'})\nreturn",
    ],
)
def test_invalid_results_are_sanitized(tmp_path, cleaners, body):
    command, _trace = acp_cli(tmp_path, body)
    with pytest.raises(CleanupError) as error:
        cleaners(command=command).clean("private text")
    assert "private text" not in str(error.value)


def test_missing_cli_and_oversized_input_fail_without_invocation(tmp_path, cleaners):
    cleaner = cleaners(command=str(tmp_path / "absent"))
    assert not cleaner.available
    with pytest.raises(CleanupError, match="agy"):
        cleaner.clean("hello")
    with pytest.raises(CleanupError, match="long"):
        cleaner.clean("x" * (MAX_INPUT_CHARS + 1))


def test_empty_input_needs_no_cli(tmp_path, cleaners):
    assert cleaners(command=str(tmp_path / "absent")).clean(" \n") == ""


def test_desktop_path_resolves_only_default_user_installed_agy(tmp_path, cleaners):
    installed = str(tmp_path / ".local" / "bin" / "agy")
    with (
        patch("pathlib.Path.home", return_value=tmp_path),
        patch(
            "shutil.which",
            side_effect=lambda name: installed if name == installed else None,
        ),
    ):
        assert cleaners().available
        assert not cleaners(command="custom-missing").available


def test_timeout_is_finite_and_sanitized(tmp_path, cleaners):
    command, _trace = acp_cli(tmp_path, "import time;time.sleep(5)")
    with pytest.raises(CleanupError, match="timed out"):
        cleaners(command=command, timeout=0.1).clean("private text")


def test_excessive_cli_output_is_bounded(tmp_path, cleaners):
    command, _trace = acp_cli(
        tmp_path, "sys.stdout.write('x'*2_000_000);sys.stdout.flush()"
    )
    with pytest.raises(CleanupError, match="large"):
        cleaners(command=command).clean("private text")


def test_nonzero_exit_is_sanitized(tmp_path, cleaners):
    command, _trace = acp_cli(tmp_path, "print('private text',flush=True);sys.exit(7)")
    with pytest.raises(CleanupError) as error:
        cleaners(command=command).clean("private text")
    assert "private text" not in str(error.value)


def test_missing_or_malformed_json_result_is_rejected(tmp_path, cleaners):
    command, _trace = acp_cli(tmp_path, "print('not json',flush=True)")
    with pytest.raises(CleanupError, match="response"):
        cleaners(command=command).clean("hello")


def test_model_output_length_is_bounded(tmp_path, cleaners):
    body = (
        "send({'jsonrpc':'2.0','method':'session/update','params':"
        "{'sessionId':params['sessionId'],'update':{'sessionUpdate':'agent_message_chunk',"
        "'content':{'type':'text','text':'x'*" + str(MAX_OUTPUT_CHARS + 1) + "}}}})"
    )
    command, _trace = acp_cli(tmp_path, body)
    with pytest.raises(CleanupError, match="large"):
        cleaners(command=command).clean("hello")


def test_permission_request_is_denied_and_result_is_rejected(tmp_path, cleaners):
    marker = tmp_path / "denied"
    body = (
        "send({'jsonrpc':'2.0','id':'permission','method':'session/request_permission',"
        "'params':{'sessionId':params['sessionId'],'options':[]}})\n"
        "answer=json.loads(sys.stdin.readline())\n"
        "assert answer['result']['outcome']['outcome']=='cancelled'\n"
        f"pathlib.Path({str(marker)!r}).touch()"
    )
    command, _trace = acp_cli(tmp_path, body)
    with pytest.raises(CleanupError, match="action"):
        cleaners(command=command).clean("hello")
    assert marker.exists()


def test_filesystem_request_is_refused_without_reading(tmp_path, cleaners):
    body = (
        "send({'jsonrpc':'2.0','id':'read','method':'fs/read_text_file',"
        "'params':{'sessionId':params['sessionId'],'path':'/private'}})\n"
        "answer=json.loads(sys.stdin.readline())\n"
        "assert answer['error']['code']==-32601"
    )
    command, _trace = acp_cli(tmp_path, body)
    with pytest.raises(CleanupError, match="action"):
        cleaners(command=command).clean("hello")


def test_cancel_removes_only_own_private_namespace(tmp_path, cleaners):
    command, trace = acp_cli(tmp_path)
    unrelated = tmp_path / "keep"
    unrelated.write_text("unrelated")
    cleaner = cleaners(command=command)
    assert cleaner.clean("hello") == "Corrected text."
    events = [json.loads(line) for line in trace.read_text().splitlines()]
    namespace = Path(events[0]["cwd"])
    assert namespace.name.startswith("nerd-dock-cleanup-")
    assert namespace.exists()
    cleaner.cancel()
    assert wait_for(lambda: not namespace.exists(), timeout=2)
    assert unrelated.read_text() == "unrelated"


def start_cleanup(cleaner):
    errors = []

    def work():
        try:
            cleaner.clean("private text")
        except CleanupError as error:
            errors.append(str(error))

    worker = threading.Thread(target=work)
    worker.start()
    return worker, errors


def long_prompt(tmp_path):
    started = tmp_path / "started"
    sentinel = tmp_path / "child-survived"
    child = (
        f"import time,pathlib;time.sleep(.6);pathlib.Path({str(sentinel)!r}).touch()"
    )
    body = (
        "import subprocess,time\n"
        f"subprocess.Popen([sys.executable,'-c',{child!r}])\n"
        f"pathlib.Path({str(started)!r}).touch()\n"
        "time.sleep(5)"
    )
    command, _trace = acp_cli(tmp_path, body)
    return command, started, sentinel


def test_timeout_kills_process_group_including_children(tmp_path, cleaners):
    command, started, sentinel = long_prompt(tmp_path)
    cleaner = cleaners(command=command, timeout=0.2)
    worker, errors = start_cleanup(cleaner)
    assert wait_for(started.exists, timeout=1)
    worker.join(timeout=1)
    assert not worker.is_alive()
    assert errors
    assert "timed out" in errors[0]
    time.sleep(0.65)
    assert not sentinel.exists()


def test_cancel_before_clean_never_launches_process(tmp_path, cleaners):
    cleaner = cleaners(command=str(tmp_path / "absent"))
    cleaner.cancel()
    cleaner.cancel()
    with patch("subprocess.Popen") as popen:
        with pytest.raises(CleanupError, match="cancelled"):
            cleaner.clean("private text")
    popen.assert_not_called()


def test_cancel_kills_inference_group_without_blocking(tmp_path, cleaners):
    command, started, sentinel = long_prompt(tmp_path)
    cleaner = cleaners(command=command)
    worker, errors = start_cleanup(cleaner)
    assert wait_for(started.exists, timeout=2)
    begin = time.monotonic()
    cleaner.cancel()
    assert time.monotonic() - begin < 0.5
    worker.join(timeout=1)
    assert not worker.is_alive()
    assert errors == ["Cleanup was cancelled."]
    time.sleep(0.65)
    assert not sentinel.exists()


def test_cancel_between_resolution_and_start_never_launches(tmp_path, cleaners):
    command, trace = acp_cli(tmp_path)
    cleaner = cleaners(command=command)
    resolving, release = threading.Event(), threading.Event()

    def resolve():
        resolving.set()
        release.wait(timeout=2)
        return command

    with patch.object(cleaner, "_executable", side_effect=resolve):
        worker, errors = start_cleanup(cleaner)
        try:
            assert resolving.wait(timeout=1)
            cleaner.cancel()
        finally:
            release.set()
            worker.join(timeout=1)
    assert not worker.is_alive()
    assert errors == ["Cleanup was cancelled."]
    assert not trace.exists()


def test_prepare_is_nonblocking_and_creates_no_model_prompt(tmp_path, cleaners):
    command, trace = acp_cli(tmp_path)
    cleaner = cleaners(command=command)
    begin = time.monotonic()
    cleaner.prepare()
    assert time.monotonic() - begin < 0.5

    def ready():
        events = (
            [json.loads(line) for line in trace.read_text().splitlines()]
            if trace.exists()
            else []
        )
        return any(e.get("method") == "session/set_config_option" for e in events)

    assert wait_for(ready, timeout=2)
    events = [json.loads(line) for line in trace.read_text().splitlines()]
    assert not any(e.get("method") == "session/prompt" for e in events)
    namespace = Path(events[0]["cwd"])
    cleaner.cancel()
    assert wait_for(lambda: not namespace.exists(), timeout=2)


def test_clean_deadline_includes_ongoing_prepare(tmp_path, cleaners):
    marker = tmp_path / "new"
    new_code = f"pathlib.Path({str(marker)!r}).touch()\nimport time;time.sleep(1)"
    command, _trace = acp_cli(tmp_path, new_code=new_code)
    cleaner = cleaners(command=command, timeout=0.2)
    cleaner.prepare()
    assert wait_for(marker.exists, timeout=1)
    begin = time.monotonic()
    with pytest.raises(CleanupError, match="timed out"):
        cleaner.clean("hello")
    assert time.monotonic() - begin < 0.35


@pytest.mark.skipif(
    os.environ.get("NERD_DOCK_LIVE_AGY") != "1", reason="explicit real-model probe only"
)
def test_live_agy_corrects_synthetic_grammar(cleaners):
    cleaner = cleaners()
    assert (
        cleaner.clean("she dont has 42 invoices for Alice")
        == "She doesn't have 42 invoices for Alice."
    )
