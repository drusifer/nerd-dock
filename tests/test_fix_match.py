"""`fix OLD to NEW`: reading the request and finding the words to replace."""

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

import pytest

from nerd_dock.fix_match import (
    MAX_TARGET_CHARS,
    Edit,
    Request,
    Unparsed,
    find_replace,
    parse_request,
)


def applied(target: str, old: str, new: str) -> str | None:
    """The target after the edit, or None when there is no edit."""
    edit = find_replace(target, old, new)
    if edit is None:
        return None
    return edit.apply(target)


@pytest.mark.parametrize(
    ("said", "old", "new"),
    [
        ("smeshion to session", "smeshion", "session"),
        ("smeshion with session", "smeshion", "session"),
        ("Smeshion TO session.", "Smeshion", "session"),
        ("smeshion With session!", "smeshion", "session"),
        ("smeshion to session?!", "smeshion", "session"),
        ("smeshion to session...", "smeshion", "session"),
        ("smeshion to session, ", "smeshion", "session"),
        ("new york to Boston, Mass.", "new york", "Boston, Mass"),
        ("go to the shop to going", "go", "the shop to going"),  # only the first
        ("the red car to a blue van", "the red car", "a blue van"),
        ("smeshion, to session", "smeshion,", "session"),  # punctuation around "to"
        ("smeshion to, session", "smeshion", "session"),
        ("to the shop to home", "to the shop", "home"),  # a leading "to" is a word
        ("session to 42", "session", "42"),
        ("tomorrow to today", "tomorrow", "today"),  # "to" must be a whole word
    ],
)
def test_the_first_to_or_with_after_a_word_splits_the_request(said, old, new):
    assert parse_request(said) == Request(old, new)


@pytest.mark.parametrize(
    "said",
    [
        "the failing test",
        "smeshion",
        "to session",  # nothing before the first "to"
        "with session",
        "smeshion to",
        "smeshion to .",  # NEW holds no letter or digit
        "smeshion to  ",
        "...",
        "",
    ],
)
def test_without_a_usable_old_and_new_there_is_no_request(said):
    assert parse_request(said) is Unparsed.NO_REQUEST


def test_an_old_of_more_than_three_words_is_no_request():
    assert parse_request("one two three four to five") is Unparsed.OLD_TOO_LONG
    assert isinstance(parse_request("one two three to five"), Request)


def test_the_same_words_apart_from_case_or_punctuation_are_noticed():
    assert Request("github", "GitHub").same_words
    assert Request("e-mail", "email.").same_words
    assert not Request("smeshion", "session").same_words


def test_a_misheard_word_is_replaced_and_nothing_else_changes():
    target = "  the smeshion ended.\nNext line, with  two spaces. "
    assert find_replace(target, "smeshion", "session") == Edit(6, 14, "session")
    assert applied(target, "smeshion", "session") == (
        "  the session ended.\nNext line, with  two spaces. "
    )


def test_punctuation_around_the_words_is_kept():
    target = 'He said "smeshion," then (left).'
    assert applied(target, "smeshion", "session") == 'He said "session," then (left).'
    assert applied(target, "left", "right") == 'He said "smeshion," then (right).'


@pytest.mark.parametrize(
    ("target", "old", "expected"),
    [
        ("the SMESHION ended", "smeshion", "the Session ended"),  # capital carried
        ("the smeshion ended", "SMESHION", "the session ended"),
        ("send an E-mail now", "email", "send an Session now"),  # hyphen is no letter
        ("go to New York now", "newyork", "go to Session now"),  # speech spacing
        ("go to new york now", "new york", "go to session now"),
        ("go to newyork now", "new york", "go to session now"),
        (
            "the\N{NO-BREAK SPACE}smeshion ended",
            "smeshion",
            "the\N{NO-BREAK SPACE}session ended",
        ),
        ("go to new\N{NO-BREAK SPACE}york now", "new york", "go to session now"),
    ],
)
def test_case_punctuation_and_spacing_do_not_matter(target, old, expected):
    assert applied(target, old, "session") == expected


@pytest.mark.parametrize(
    ("old", "heard"),
    [
        ("smeshion", "session"),  # 0.80
        ("form", "from"),  # a transposition, exactly 0.75
        ("sessions", "session"),
        ("sesion", "session"),
    ],
)
def test_one_wrong_letter_a_plural_or_a_transposition_is_close_enough(old, heard):
    assert applied(f"the {heard} ended", old, "meeting") == "the meeting ended"


@pytest.mark.parametrize(
    ("old", "heard"),
    [
        ("teh", "the"),  # three letters or fewer must be heard exactly
        ("cart", "cat"),
        ("cats", "cat"),
        ("an", "and"),
        ("session", "revision"),  # too different
        ("smeshion", "smash"),
    ],
)
def test_short_or_distant_words_are_never_close_enough(old, heard):
    assert find_replace(f"the {heard} ended", old, "meeting") is None


def test_a_short_word_heard_exactly_is_replaced():
    assert applied("go to the shop", "to", "at") == "go at the shop"
    assert applied("a cat sat", "cat", "dog") == "a dog sat"


def test_an_exact_match_beats_a_closer_to_the_end_near_one():
    target = "the session began and the smeshion ended"
    assert applied(target, "session", "meeting") == (
        "the meeting began and the smeshion ended"
    )


def test_the_better_near_match_wins_over_the_nearer_to_the_end_one():
    # "sessiom" scores 0.86 and "smeshion" 0.80 against "session".
    target = "a sessiom began and a smeshion ended"
    assert applied(target, "session", "x") == "a x began and a smeshion ended"


def test_equal_matches_go_to_the_one_nearest_the_end():
    target = "the session began. The session ended."
    assert applied(target, "session", "meeting") == (
        "the session began. The meeting ended."
    )


def test_equal_scores_ending_together_go_to_the_shorter_run():
    # "eebd" and "ebada eebd" both score 0.8 against "eaaebd" and end together.
    assert applied("ebada eebd", "eaaebd", "x") == "ebada x"


def test_one_to_three_words_may_match_but_no_more():
    assert applied("the red car stops", "the red car", "a van") == "a van stops"
    assert applied("a b c d session", "bcd", "x") == "a x session"  # exact, if short
    assert find_replace("aa bb cc dd ee ff", "aabbccddeeff", "x") is None


def test_a_run_of_three_words_matches_one_old_word_spoken_with_spaces():
    assert applied("see Git Hub Actions run", "github", "Forgejo") == (
        "see Forgejo Actions run"
    )


def test_old_equal_to_new_skips_the_exact_match_for_the_best_other():
    target = "one session, then sessions followed"
    assert applied(target, "session", "session") == "one session, then session followed"


def test_old_equal_to_new_with_no_other_close_match_changes_nothing():
    assert find_replace("only one session here", "session", "session") is None
    assert find_replace("the cat sat", "cat", "cat") is None  # short: no near match
    # "use github" is a near run, but it already holds the exact words.
    assert find_replace("I use github daily", "github", "GitHub") is None


def test_a_capital_is_carried_to_the_new_words():
    assert applied("Smeshion ended.", "smeshion", "session") == "Session ended."
    assert applied("it. Smeshion ended.", "smeshion", "session") == (
        "it. Session ended."
    )
    assert applied("the Smeshion ended", "smeshion", "paris") == "the Paris ended"
    assert applied("the smeshion ended", "smeshion", "session") == ("the session ended")
    assert applied("Smeshion ended.", "smeshion", "Boston") == "Boston ended."


def test_text_that_already_says_the_new_words_is_no_change():
    assert find_replace("the session ended", "sesion", "session") is None


def test_no_close_word_is_no_match():
    assert find_replace("hello there world", "smeshion", "session") is None


def test_nothing_to_search_is_no_match():
    assert find_replace("", "smeshion", "session") is None
    assert find_replace("   \n ", "smeshion", "session") is None
    assert find_replace("hello", "", "session") is None
    assert find_replace("hello", "...", "session") is None


def test_the_edit_covers_exactly_the_matched_words():
    target = "  one two. three  "
    edit = find_replace(target, "twothree", "2 3")
    assert edit == Edit(6, 16, "2 3")
    assert target[edit.start : edit.end] == "two. three"


def test_text_over_the_cap_is_not_searched():
    word = "smeshion "
    fits = word + "x " * ((MAX_TARGET_CHARS - len(word)) // 2)
    assert len(fits) <= MAX_TARGET_CHARS
    assert find_replace(fits, "smeshion", "session") is not None
    assert find_replace(fits + "xxxxxx", "smeshion", "session") is None


def test_a_long_box_is_still_searched():
    target = ("the quick brown fox jumps over the lazy dog. " * 700)[:30000]
    assert find_replace(target, "quikc", "swift") is not None
