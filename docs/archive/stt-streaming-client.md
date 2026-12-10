# Streaming dictation client: what the server gives you and what the client must do

For the `nerd-dict` project. The server is Speaches on SUPERMAN (see `stt-superman-setup.md`, `stt-prd.md`). This doc covers only what a live-dictation client needs. Everything marked **verified** was observed against the running server on 2026-11-25; everything marked **unverified** was not.

## Why a custom client

- OpenWhispr's Self-Hosted engine and Speed of Sound upload a whole recording, then wait for the full transcript (batch). Nothing in their settings changes that interval.
- OpenWhispr's custom realtime path is a managed enterprise feature (workspace, admin console, HTTPS/WSS only). It does not fit a plain-`ws://` LAN server.
- The server already streams. A client has to speak its WebSocket.

## Server facts

| Item | Value |
|---|---|
| Host | `<SERVER_IP>` (SUPERMAN, reserved), port `8000`, LAN only (<LAN_SUBNET>) |
| Software | Speaches `0.9.0-rc.3-cuda` (0.8.x breaks the realtime WebSocket; do not downgrade) |
| Model | `Systran/faster-distil-whisper-large-v3` (English only), entered exactly |
| Auth | `Authorization: Bearer <STT_API_KEY>`. Key is in `~/.config/pi-patch/stt.env` on the machine that deployed it. Never commit it. |
| Batch endpoint | `POST /v1/audio/transcriptions` (multipart `file`, `model`). **Verified** working. |
| Realtime endpoint | `ws://<SERVER_IP>:8000/v1/realtime?intent=transcription&model=Systran/faster-distil-whisper-large-v3` (URL-encode the `/` in the model as `%2F`). **Verified.** |
| Public route | `GET /health` needs no key (rc.3). Everything else does. |

Server workaround in place: `LOOPBACK_HOST_URL=http://localhost:8000` in the container env. Without it the realtime transcription step fails (`fastapi_middleware_astack` assertion in the in-process call). Do not remove it.

## Realtime protocol (OpenAI Realtime, transcription mode)

Connect with the Bearer header on the WebSocket handshake. (The Speaches fix also accepts `X-API-Key` or `?api_key=`; **unverified**.)

**Client sends**

1. Session setup, immediately after connect (GA dialect, **verified**: the server answers `session.updated`):

   ```json
   {"type":"session.update","session":{"type":"transcription","audio":{"input":{
     "format":{"type":"audio/pcm","rate":24000},
     "transcription":{"model":"Systran/faster-distil-whisper-large-v3"},
     "turn_detection":{"type":"server_vad"}}}}}
   ```

   The older "beta" dialect (`transcription_session.update` with `input_audio_format: "pcm16"`) is implemented in the probe as `DIALECT=beta` but was not needed.

2. Audio, repeatedly: `{"type":"input_audio_buffer.append","audio":"<base64 PCM16 mono 24 kHz little-endian>"}`. The probe sends 100 ms chunks (4800 bytes) at real-time pace; that works.

3. Optionally `{"type":"input_audio_buffer.commit"}` to force a final transcript at the end of a dictation.

**Server sends** (observed order, 4.9 s clip):

```
session.updated / session.created
input_audio_buffer.speech_started
input_audio_buffer.speech_stopped
input_audio_buffer.committed
conversation.item.created
conversation.item.input_audio_transcription.completed   <- the text, in "transcript"
```

Important behavior:
- Text arrives **per utterance, after a pause**, in `...transcription.completed` events. No word-level `.delta` events were seen. Result: text appears at each pause, not word by word.
- VAD is server-side (`server_vad`). A pause ends an utterance; latency from end of speech to text was about 2 s in the probe on a 4.9 s clip, including the time the probe kept sending.
- Whisper can hallucinate on near-silence (the probe saw a stray "Thanks."). The client should drop very short or known-junk transcripts, or only open the mic while the hotkey is held.
- **Unverified:** shorter pause detection. OpenAI's `turn_detection` accepts `silence_duration_ms` and `threshold`. Speaches' support for them is not confirmed. Test values such as 300 to 500 ms and look at whether text appears sooner.

## Reference implementation

`cluster/scripts/stt_realtime_probe.py` (pure Python standard library, no `websockets` package). It decodes any audio file with ffmpeg, connects, sends the session update, streams the audio paced in real time, and prints every event with a timestamp. Run: `make stt-realtime-probe AUDIO=<file> [DIALECT=ga|beta]` from `cluster/`. It contains a working handshake, frame masking and frame reading you can lift, or replace with the `websockets` library.

## What the client needs

Functional:
1. **Hotkey**: push-to-talk (hold) and/or toggle. Global, works when another app has focus.
2. **Mic capture**: mono, resampled to 24 kHz PCM16, in about 100 ms chunks.
3. **Streaming**: one WebSocket per dictation (or per session), session update, then append events, close or commit at the end.
4. **Output**: on each `...transcription.completed`, insert the text into the focused window (keystroke injection or clipboard paste). Add a trailing space between utterances.
5. **Config** (file or env, never in git): server URL, API key, model, silence duration, hotkey, output mode.
6. **Reconnect**: the server may be rebooting (SUPERMAN reboots weekly and after Windows updates). Retry with backoff and show a clear status.

Platforms: Windows is the primary target (SUPERMAN's owner dictates there). macOS and Linux are nice to have, so keep audio, hotkey and typing behind small per-OS adapters.

Non-functional:
- Works on the LAN only; no cloud fallback (see `stt-prd.md` N1).
- Do not log the API key or the transcripts to shared places.
- Small and dependency-light. Suggested libraries: `sounddevice` (mic), `pynput` or `keyboard` (hotkey), `pyautogui` or `pynput` or clipboard (output), `websockets` (or the stdlib client in the probe).

## Acceptance tests

1. With the server up, hold the hotkey, say two sentences with a pause between them. The first sentence appears in the target app within about 2 s of the pause, before you finish the second.
2. Release the hotkey mid-sentence: the partial utterance is committed or discarded predictably (decide and document which).
3. Server down: client reports it and recovers when the server returns, without a restart.
4. Wrong key: a clear error, not a hang.
5. No stray text when you hold the hotkey and say nothing.

## Open questions

- Does Speaches honor `silence_duration_ms` and `threshold` in `turn_detection`? (Controls how fast text appears.)
- Can the model emit partial hypotheses (deltas) in this version? None observed.
- Typing versus paste: which survives more target apps (terminals, browsers, Electron)?
- A client reconnecting every dictation, or one long-lived session per app run. Check how Speaches handles idle sessions (the model unloads after 300 s idle, so the first request after idle is slower).
