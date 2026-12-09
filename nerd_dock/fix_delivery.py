"""One outcome for each `fix`: the words kept, or a correction sent or to paste.

Nothing here removes text or enters a correction: `field_replace` does both, and
only when it is switched on. No model is asked: `fix_match` finds the words.
"""

from collections.abc import Callable
from dataclasses import dataclass

from nerd_dock.box_memory import Source
from nerd_dock.field_replace import FieldReplacer, Replacement
from nerd_dock.fix_match import Edit, Unparsed, find_replace, parse_request

NOT_REPLACED = "Not replaced. Delete the old text, then paste."
NOT_READ = (
    "Couldn't safely read your box. This fixes my last dictation: check before pasting."
)
SPOKEN_TOO = "Also delete the spoken words."
SENT = "Fix sent to your box. Check it."
UNCERTAIN = "Your field may have changed. Check it: the old text may be gone."
PRIVATE = "Fix skipped in a private field."
# The words were kept, so none of these says "Nothing changed".
BARE = "Nothing followed 'fix'. Your words were kept."
NOTHING_TO_FIX = "Nothing to fix"
NO_REQUEST = "Say 'fix OLD to NEW' (or 'with'). Your words were kept."
OLD_TOO_LONG = "Fix skipped: name at most three words to replace. Your words were kept."
CASE_ONLY = "Fix skipped: only capitals or punctuation differ. Your words were kept."
NO_MATCH = "No match for that in your box. Your words were kept."


@dataclass(frozen=True)
class Outcome:
    status: str = ""
    error: str | None = None  # also notified, with the failure cue
    correction: str = ""  # produced: Output text, Copy correction
    old: str = ""  # set once keys were sent: Copy old text, clipboard left alone


def decide(description: str, source: Source) -> Edit | Outcome:
    """The edit to make, or why the spoken words are kept as they were."""
    if not description:
        return Outcome(status=BARE)
    if not source.text.strip():
        return Outcome(status=NOTHING_TO_FIX)
    request = parse_request(description)
    if request is Unparsed.NO_REQUEST:
        return Outcome(status=NO_REQUEST)
    if request is Unparsed.OLD_TOO_LONG:
        return Outcome(status=OLD_TOO_LONG)
    if edit := find_replace(source.text, request.old, request.new):
        return edit
    return Outcome(status=CASE_ONLY if request.same_words else NO_MATCH)


def _paste_message(token, source: Source) -> str:
    message = NOT_REPLACED if source.from_box else NOT_READ
    if getattr(token, "landed", ""):
        return f"{message} {SPOKEN_TOO}"
    return message


def deliver(
    entry,
    token,
    source: Source,
    edit: Edit,
    private: bool,
    replacer: FieldReplacer,
    settle: Callable[[Outcome], None],
) -> None:
    """Settle a found edit: replace it in the box, or offer it to paste."""
    if private:
        entry.discard_passage(token)
        settle(Outcome(error=PRIVATE))
        return
    correction = edit.apply(source.text)

    def replaced(result: Replacement) -> None:
        if result is Replacement.SENT:
            outcome = Outcome(status=SENT, correction=correction, old=source.text)
        elif result is Replacement.UNCERTAIN:
            outcome = Outcome(error=UNCERTAIN, correction=correction, old=source.text)
        else:
            entry.discard_passage(token)
            outcome = Outcome(
                error=_paste_message(token, source), correction=correction
            )
        settle(outcome)

    replacer.replace_box(token, source, edit, replaced)
