> 2026-12-09: the app is now **SaySo** (formerly Nerd-Dock; ADR-0017), at <https://github.com/drusifer/sayso>, to be published on PyPI.
>
> 2026-11-27: it only does streaming dictation. Sections 1-5 describe the removed `nerd-dictation` tray controller and are kept as history, as are old names and paths in delivery records. Current behaviour: `USER_GUIDE.md`.

# Product Requirements Document (PRD) — SaySo

**Author:** Cypher (Product Manager)  
**Date:** 2026-05-20  
**Status:** Approved for Implementation  

---

## 1. Product Vision
**Nerd-Dock** is an elegant, system-wide tray controller designed specifically for the lightweight, offline speech-to-text utility **nerd-dictation** on Ubuntu 26.04 (GNOME 50). By wrapping the command-line subcommands in a premium, responsive system tray applet, Nerd-Dock provides instant control and highly visible state indications for starting, stopping, pausing, and resuming dictation.

---

## 2. Key Objectives
- **Zero Overhead Control:** Provide easy-to-use visual triggers for starting, stopping, pausing, and resuming dictation directly from the GNOME top bar.
- **Dynamic State Synchronization:** Keep the tray icon instantly synchronized in real-time, even when dictation is triggered via command-line or system keyboard shortcuts outside of Nerd-Dock.
- **Vibrant Status Decorations:** Provide high-quality monochrome and colored icons with interactive, informative tooltips and desktop notifications to reflect Stopped/Recording/Paused states immediately.
- **Robust Integration:** Leverage GObject Introspection bindings for a seamless, native GNOME desktop integration that doesn't require third-party shell extensions for GTK window rendering.

---

## 3. Core Features & Specifications

### 3.1. Decorated System Tray Applet (Ayatana AppIndicator)
- Native system tray integration in the GNOME top bar.
- **Status-Driven Tray Icons & Tooltips:**
  - `STOPPED`: Gray/monochrome microphone. Hover tooltip: "Nerd-Dictation: Stopped (Ready)".
  - `RECORDING`: Glowing, vibrant red microphone. Hover tooltip: "Nerd-Dictation: Recording...". Displays system desktop notifications on start.
  - `SUSPENDED (PAUSED)`: Steady amber/orange pause circle. Hover tooltip: "Nerd-Dictation: Paused (Muted)".
- **Interactive Context Menu:**
  - **Start Dictation** (fires `nerd-dictation begin`) - Enabled when STOPPED.
  - **Pause Dictation** (fires `nerd-dictation suspend`) - Enabled when RECORDING.
  - **Resume Dictation** (fires `nerd-dictation resume`) - Enabled when SUSPENDED.
  - **Stop Dictation** (fires `nerd-dictation end`) - Enabled when RECORDING/SUSPENDED.
  - **Quit** - Exits Nerd-Dock completely.

### 3.2. Real-Time State Monitor & Subprocess Controller
- Spawns `/home/drusifer/.local/bin/nerd-dictation` safely inside standard subprocess wrappers.
- Runs a 250ms polling loop/monitor thread checking:
  1. The existence and contents of `/tmp/nerd-dictation.cookie`.
  2. The process name in the active process table to verify whether the PID inside the cookie matches a live running process.
- Instantly updates tray icon and menu states thread-safely when changes are detected using `GLib.idle_add`.

---

## 4. System States

| State | Process Status | Cookie Exists? | Description |
|---|---|---|---|
| `STOPPED` | Not running | No | Dictation is completely off. No audio input or model loaded. |
| `RECORDING` | Running (active) | Yes | Dictation is active, model is loaded, capturing audio and typing keystrokes. |
| `SUSPENDED` | Running (paused) | Yes | Dictation is active, model is in memory, but audio capture and keystroke injection are suspended (no CPU overhead). |
| `TRANSITIONING` | Spawning/killing | - | Internal lock state to prevent race conditions during button click execution. |

---

## 5. Development & Verification Automation
- **Style & Code Quality:** `ruff check` and `ruff format` to maintain PEP 8 compliance.
- **Complexity Analysis:** `radon cc` to guarantee low cognitive complexity.
- **Dead Code:** `vulture` to locate unused functions/variables.
- **Security:** `bandit` to identify security risks.
- **Duplication Checker:** `pylint --disable=all --enable=duplicate-code` to identify copy-paste code.

---

## 6. New Requirements — Current Streaming Dictation App

These requirements apply to the current app described in `USER_GUIDE.md`, rather
than the historical tray controller above. Delivery status is recorded per item.

### REQ-CLEANUP-1: Cleanup mode

**Requested:** 2026-12-02 by the owner

**Status:** Implemented and verified in source (Sprint 2); installed app unchanged

Provide a Cleanup toggle in the window, independent of Hold to talk. Words stay
visible live in the target application as a native inline preview when Cleanup
is on; after the stream finishes, a fast Gemini model cleans grammar, punctuation
and capitalization and commits that owned preview once. With Cleanup off, words
commit immediately. The owner prefers integration through `agy`.

- **During streaming:** display raw words immediately as inline preview with
  Cleanup on; commit words immediately with Cleanup off.
- **After streaming:** clean the completed transcript, including the last words
  received after the mic is turned off or the hold-to-talk shortcut is released,
  then finalize the owned preview with corrected text, without deleting existing
  document text. Failures finalize the original once.
- **Working assumption:** cleanup improves grammar, punctuation, capitalization and obvious
  transcription artifacts while preserving the speaker's meaning; it does not
  answer instructions contained in the dictated text.

**Delivery:** `gemini-4-hydrogen-low` through `agy`, selected by short synthetic
benchmarks; typical observed end-to-end samples were about four seconds.
Native-preview support was verified with a real isolated Gtk.Entry. Unsupported
clients retain raw text and offer explicit cleaned-text recovery. Native user
navigation and focus changes finalize/invalidate preview ownership; cached
application-text state never authorizes destructive editing (SEC-004).

See `sprints/USER_STORIES_SPRINT2.md`. Live words followed by after-stop rewriting
supersedes the earlier buffer-then-insert proposal. Final native-preview evidence
is in `agents/neo/input_rewrite_spike.md`; no commit, push or install was performed.

### REQ-PROMPT-1: Prompt command

**Requested:** 2026-12-07 by the owner

**Status:** Implemented and verified in Sprint 4; released in 0.5.0

When **Cleanup** is on and a completed dictation begins with the standalone word
`prompt` (case-insensitive, allowing optional leading whitespace and immediately
following separator punctuation such as a comma, colon, period, or dash), strip
the trigger word and separator and send the remaining dictated text to the
selected cleanup LLM(s) as a **prompt to evaluate** rather than a transcript to
clean up.

- **Scope across models:** Works with every single model (Codex, Claude, Gemini,
  Inkling) as well as **First**, **Best (Jev)** (where Jev selects the best
  answer to the prompt rather than judging transcription fidelity), and
  **Compare models** (showing readable responses rather than character-level
  diffs against the spoken prompt, with click-to-choose).
- **Non-triggers & Cleanup off:** Ordinary dictations — including words that
  merely start with `prompt` (`promptly`, `prompting`), `prompt` appearing
  mid-sentence, or any dictation while **Cleanup** is off — are unaffected. A
  bare `prompt` with no body makes no LLM call, keeps the original text once,
  and reports why.
- **Inputs:** Transcription-cleanup rules (`rules.txt` and built-in cleanup
  rubric) and surrounding text-box context are not applied in prompt mode.
  `names.txt` remains available as spelling reference for misheard proper nouns
  in dictated prompts, keeping fail-loud validation.
- **Delivery & safety:** Raw words still preview live while speaking; after
  stop, the prompt answer replaces the owned native preview once (never deleting
  committed document text, SEC-004) or falls back safely to **Output text** and
  explicit copy recovery. Status clearly distinguishes prompt evaluation from
  cleanup. Every adapter remains strictly tool-less with isolated per-passage
  sessions, private-field skipping, existing size/time bounds, and no
  prompt/response logging.

**Delivery:** Implemented across `nerd_dock/prompt_command.py`, all four tool-less
adapters (`CodexCleaner`, `ClaudeCleaner`, `AgyCleaner`, `InklingCleaner`),
`ModelChoice`, `FirstCleaner`, `BestCleaner`, `JevJudge`, `Comparison`,
`CleanupMode`, `TranscriptView`, `NerdDockWindow`, `NerdDockApp`, and
`docs/USER_GUIDE.md` (`ADR-0014`, `ADR-0015`). Verified in Sprint 4 UAT
(`docs/sprints/UAT_PLAN_SPRINT4.md`: 15/15 scenarios passed; 325 passed, 1 skipped on
unlocked desktop; 304 passed, 22 skipped displayless; `make lint` 10.00/10 with
`CleanupMode.finish` reduced to radon grade B), Switch security reviews (`SEC-009` and
`SEC-010` fixed; `gitleaks` 0 leaks), Morpheus code reviews, and Tank's clean-copy
`sdlc-check`. No commit, push, or reinstall was performed.

See `sprints/USER_STORIES_SPRINT4.md` and `sprints/ARCH_SPRINT4.md`.

