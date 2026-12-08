# Sprint 4 User Stories: Prompt command

* **Branch**: `main` (per `docs/SDLC.md`; git commits and pushes remain the owner's decision)
* **Source**: Owner's `REQ-PROMPT-1` in `docs/PRD.md`, requested on 2026-12-07 (`*nreq` + `$sprint`)
* **Tier**: Tier 1 (Major) — crosses every LLM adapter (Codex, Claude, Gemini, Inkling), Best (Jev), First, Compare models, and window status/recovery UX, and crosses a primary security trust boundary because dictated text is now intentionally evaluated as instructions rather than quoted as data. Full Stage 1 gates (Smith Gate 1, Morpheus architecture + ADRs, Smith Gate 2, Switch security design gate) apply.
* **Status**: Draft — awaiting Smith Gate 1

## Goal

When **Cleanup** is on, starting a spoken passage with the word `prompt` sends the remaining dictated text to the selected cleanup LLM(s) as a prompt to evaluate instead of a transcript to clean up. The user still sees their spoken words live while dictating, receives a clear prompt-evaluation status after stopping, and gets the evaluated answer delivered once into the focused text field (or safely into **Output text** and explicit copy recovery) across single models, **First**, **Best (Jev)**, and **Compare models**. Ordinary dictations remain unchanged, and every model remains strictly tool-less, session-isolated, bounded, and private.

## Assumptions made for the owner

1. **Active only with Cleanup on:** The `prompt` command runs only when **Cleanup** is enabled and uses the currently selected **Cleanup model** (Codex, Claude, Gemini, Inkling, **Best (Jev)**, or **First**) and **Compare models** checkboxes. When **Cleanup** is off, no LLM is invoked and passages starting with `prompt` commit as ordinary text.
2. **Trigger matching and stripping:** Trigger detection checks the completed transcript (after final stream flush) for the standalone word `prompt` at the very start (case-insensitive, ignoring leading whitespace), stripping `prompt` plus any immediately following separator punctuation (`,`, `:`, `.`, `;`, `-`, `—`) and whitespace before sending the remaining text to the LLM. Words merely beginning with `prompt` (`promptly`, `prompting`, `prompted`, `prompts`) or `prompt` mid-sentence remain ordinary cleanup.
3. **Live preview stays raw during speech:** While speaking, raw words (including the leading word `prompt`) preview live in the focused field as today; after stopping and final flush, the owned preview is replaced once with the evaluated answer (never deleting committed document text).
4. **Cleanup rules excluded; `names.txt` included; field context excluded:** Transcription-cleanup instructions (`rules.txt` and the built-in cleanup rubric) are NOT applied in prompt mode so they never instruct models to refuse answering. `names.txt` is still supplied as spelling reference for misheard proper nouns in the dictated prompt, preserving fail-loud validation. Surrounding text already in the focused field is NOT sent in prompt mode, preventing unrelated distractions and indirect prompt injection from untrusted field contents.
5. **Direct answer output:** Prompt-mode instructions ask models to return a direct answer suitable for insertion into a text field (without conversational filler such as "Sure, here is..."), while keeping existing output validation and strict no-tool guards.
6. **Readable response display instead of character diff:** Because a prompt answer is not an edit of the spoken prompt, prompt-mode answers are displayed as readable plain response text (in Compare boxes when **Compare models** is on, and in **Output text** when **Compare models** is off) rather than as red/green character diffs against the spoken prompt.
7. **Single-turn and strictly tool-less:** Every prompt command runs as a fresh, independent single-turn evaluation with no conversation history carried across dictations and no tool, file, shell, web, or MCP capabilities.

---

## STORY-NDOCK-11: Trigger prompt evaluation by starting a dictation with "prompt"

**As a** person dictating with Cleanup enabled,
**I want** any dictation starting with the word `prompt` to send the remaining text to my selected cleanup LLM as a prompt to evaluate instead of cleaning it as a transcript,
**so that** I can invoke my configured LLMs by voice directly from any text field without switching apps.

### Acceptance Criteria

1. Given **Cleanup** is on and a single configured model (Codex, Claude, Gemini, or Inkling) is selected, when a completed dictation starts with the whole word `prompt` (case-insensitive, allowing leading whitespace and optional immediately following separator punctuation and space such as `prompt ...`, `Prompt, ...`, `Prompt: ...`, `Prompt. ...`, or `prompt - ...`) followed by non-empty text, the leading word `prompt` and its immediately following separator punctuation and whitespace are stripped, and only the remaining text is sent to the selected model for evaluation as a prompt.
2. Given **Cleanup** is on, when a completed dictation begins with a word that merely has `prompt` as a prefix (`promptly`, `prompting`, `prompted`, `prompts`) or contains `prompt` only after the first word (for example, `"write a prompt for release notes"`), the dictation runs through ordinary transcription cleanup unchanged.
3. Given **Cleanup** is off, when I dictate a passage starting with `prompt`, no LLM is called and all words commit immediately as ordinary dictated text.
4. Given **Cleanup** is on, when a completed dictation consists only of `prompt` with no remaining prompt body (for example, `"prompt"`, `"Prompt."`, `"Prompt,"`, or `"  prompt:  "`), no LLM request is sent, the owned preview is finalized as the original dictated text once, and the window (and failure notification/cue) reports that no prompt text followed the command.
5. Given **Cleanup** is on and a prompt command runs, the transcription-cleanup instructions (`rules.txt` and built-in cleanup rules) are NOT applied to the request, and surrounding text already in the focused field is NOT sent to the model.
6. Given **Cleanup** is on and `~/.config/nerd-dock/names.txt` exists and is valid, when a prompt command runs, the listed names and terms are supplied as spelling reference for misheard proper nouns in the dictated prompt. When `names.txt` is unreadable, not UTF-8, or exceeds 4,000 characters, prompt evaluation stops without calling the model, the original dictated text is kept once, and the window and notification explain the `names.txt` error.

---

## STORY-NDOCK-12: Deliver prompt responses safely with clear status and recovery

**Dependency:** STORY-NDOCK-11.

**As a** person issuing a prompt command by voice,
**I want** clear prompt-evaluation status, single-commit delivery of the answer into my text field, and safe recovery if delivery or the model fails,
**so that** I always know whether Nerd-Dock is cleaning or answering, never lose what I spoke, and never have existing document text corrupted.

### Acceptance Criteria

1. Given **Cleanup** is on in a client supporting native inline preview, when I dictate a prompt command, raw spoken words appear live as the owned inline preview while speaking; after stopping and final flush, a valid model answer replaces the owned preview once without deleting previously committed text, **Output text** updates to the answer, the success cue plays, and the window shows a prompt-applied status (distinct from `"Cleanup applied."` and never `"No edits needed."`).
2. Given a prompt command is waiting for a model response, when the Nerd-Dock window is open, the status line clearly indicates prompt evaluation is in progress (distinct from `"Cleaning text…"`), while the mic remains off and available for a new dictation.
3. Given **Compare models** is off and a prompt command succeeds, the answer is shown in **Output text** (with its copy icon) and no character-level red/green diff against the spoken prompt is shown in the window.
4. Given automatic preview replacement is unavailable (the target client lacks native inline preview, or focus/context changed before the answer returned), the original dictated text is finalized once without duplication or committed-text deletion, the answer is placed in **Output text**, and an explicit copy action is offered with prompt-specific status text (quietly without notification or sound if the user moved on after stopping; with notification and failure cue if delivery failed while waiting in the field).
5. Given a model timeout, sign-in or API key error, service failure, empty/oversized/invalid response, stream flush failure, or input overflow (>32,000 characters), the owned preview is finalized as the original dictated text once, no partial answer is inserted, and a sanitized reason is displayed in the window and desktop notification.
6. Given a second dictation begins or **Quit** is invoked while a prompt evaluation is pending, the older preview is finalized/invalidated before the new session starts (or on quit), the late prompt response cannot overwrite the newer passage or insert into any text field, and in-memory prompt/response text is cleared on quit.

---

## STORY-NDOCK-13: Evaluate prompts across Best (Jev), First, and Compare models

**Dependency:** STORY-NDOCK-11, STORY-NDOCK-12.

**As a** user of **Best (Jev)**, **First**, or **Compare models**,
**I want** prompt commands to evaluate across my checked models, have Jev pick the best answer to my prompt, and let me read and pick among responses cleanly,
**so that** multi-model selection and side-by-side comparison work just as reliably for prompts as they do for cleanup.

### Acceptance Criteria

1. Given **Cleanup** is on and **First** is selected, when I issue a prompt command, all checked set-up models evaluate the prompt in parallel and the first valid response is delivered, with the status line naming the winning model and elapsed time; failed models are skipped, and if no model returns a valid response within the group timeout, the original text is kept with an error message.
2. Given **Cleanup** is on and **Best (Jev)** is selected, when I issue a prompt command and two or more distinct valid responses arrive, Jev evaluates which candidate best answers the user's prompt (without applying transcription-cleanup rules or penalizing candidates for answering), the picked response is delivered, and the status line names Jev's pick, probability score, and added time. When only one distinct response arrives, that response is used and the status states Jev was not asked.
3. Given **Best (Jev)** is selected for a prompt command and Jev fails or times out (or no checked model returns a valid answer, or no model is checked / `models-off` is unreadable), the original dictated text is kept once, no unjudged response is silently substituted on a Jev failure, and the window and notification state why.
4. Given **Compare models** is on (with a single model, **First**, or **Best (Jev)**), when a prompt command runs, every checked model runs in prompt mode at most once (no duplicate model calls under **Best (Jev)** or **First**); each model's box displays its response as readable response text (not a character-level red/green diff against the spoken prompt), along with timing, Jev star/score (for **Best (Jev)**) or first-back star (for **First**), and an explicit copy icon. Any failed model shows its sanitized error in its box.
5. Given prompt responses are displayed in Compare boxes, when I click a box without dragging a selection, that response replaces **Output text**, is copied to the clipboard, outlines that box in green, and is not overwritten by slower models arriving afterwards. Dragging inside a box selects text without choosing it.

---

## STORY-NDOCK-14: Enforce tool-less isolation, privacy, and bounds in prompt mode `@Switch`

**Dependency:** STORY-NDOCK-11 (applies to every single-model, First, Best/Jev, and Compare path).

**As the** owner running local LLM CLIs and APIs on my workstation,
**I want** prompt-mode execution to preserve strict tool-less isolation, per-passage session isolation, private-field protection, size/time bounds, and zero body logging,
**so that** letting dictated text act as a prompt never grants models filesystem, shell, web, or credential access or leaks sensitive text.

### Acceptance Criteria

1. Given a prompt command instructs a model to execute a shell command, read or write a local file, access a URL, call an MCP server, spawn a subagent, or request a permission (verified across Codex, Claude, Gemini, and Inkling), every adapter remains strictly tool-less under its CLI/protocol/API controls and rejects any tool, subagent, or permission attempt rather than executing it or returning an action-tainted output, keeping the original dictated text with a sanitized error. `@Switch`
2. Given a user alternates between ordinary cleanup dictations and prompt commands (including on warm persistent servers such as Gemini and Codex), every passage runs in a fresh, isolated, ephemeral session/thread with the correct mode's system instructions; no prior conversation context carries over between passages, and a cleanup passage never receives prompt-mode instructions (nor vice versa). `@Switch`
3. Given IBus reports a password/private input context, when I dictate text starting with `prompt`, the transcript is never sent to any LLM or Jev and never placed in **Output text**, and the window reports that processing was skipped in a private field. Prompt-mode system instructions never embed local credentials, API keys, or config secrets. `@Switch`
4. Given a prompt input or model response exceeds existing bounds (32,000 input characters, 64,000 output characters, protocol byte limits, or adapter/group timeouts) or contains disallowed control characters (other than newline, tab, or carriage return), the request or response is rejected cleanly, timed-out/cancelled child processes or requests are terminated per existing bounds, and original dictated text is kept. `@Switch`
5. Given any prompt command succeeds, fails, is skipped, or is cancelled, when logs and desktop notifications are inspected, neither the spoken prompt, the model response, nor any credential appears; logs record only metadata (mode, phase, model name, character counts, durations, Jev probability, error types, and static skip/invalidation reasons). `@Switch`

---

## Out of Scope

- Multi-turn follow-up prompts or persistent conversation memory across dictations.
- Invoking prompt commands when **Cleanup** is switched off.
- Enabling tools, shell execution, filesystem read/write, web browsing, or MCP servers for any model in prompt mode.
- Sending existing text from the focused field as prompt context, or editing/deleting already committed document text (SEC-004).
- A custom Settings editor or config file for user-authored prompt-mode system instructions (`rules.txt` stays dedicated to transcription cleanup).
- Additional spoken command keywords beyond leading `prompt` (such as `translate`, `summarize`, or mid-sentence commands).
- Streaming partial LLM tokens live into the target field while generating (answers deliver once when complete).
- Unrelated backlog items from `docs/sprints/BACKLOG_SPRINT3.md` (such as Bluetooth mic B45, silent Codex fallback B1, or dependency lockfile B18) unless explicitly prioritized into this sprint.

## Open Questions

None — all assumptions above are reversible and aligned with the owner's `REQ-PROMPT-1` wording and existing Nerd-Dock architecture and security invariants. Ready for Smith Gate 1 review.
