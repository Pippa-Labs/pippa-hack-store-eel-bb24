"""Tests for the App Finder lint in scripts/check.py: the warnings about a
name, summary or example phrases written to be suggested more often, rather
than to describe what the app does.

NOT a test of your app, and not a file you need to touch. Each test builds a
manifest of its own, so nothing here depends on the app this repository holds.

The codes and limits are Pippa's own (the runtime's publish lint), so a change
to one here has to be the same change there. Every finding is a WARNING: the
lint never changes whether a push publishes.
"""

from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check  # noqa: E402
import routing_check  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def tides(**app) -> dict:
    """A small honest app: one job, said in its own words."""
    return {
        "manifest_version": 1,
        "persistence": "none",
        "app_author_name": "Tidewatcher",
        "category": "weather",
        "app": {"id": "hack.tide_times", "name": "Tide Times", "version": "0.1.0",
                "summary": "Says when the next high tide is at a port you name, and how high it is.",
                **app},
        "agent_types": ["personal"],
        "outcomes": [{
            "id": "tide.times",
            "summary": "Say when the next high tide is at a named port",
            "example_phrases": ["when is high tide at", "tide times for", "next high tide at",
                                "how high is the tide at", "is the tide in at"],
            "inputs": [{"name": "port", "type": "string", "required": False,
                        "description": "The port the message names, or an empty string."}],
            "output": [{"name": "next_high", "type": "string"}],
        }],
    }


def with_phrases(*lists) -> dict:
    data = tides()
    first = data["outcomes"][0]
    data["outcomes"] = []
    for number, phrases in enumerate(lists):
        outcome = copy.deepcopy(first)
        outcome["id"] = f"tide.times{number}"
        outcome["example_phrases"] = list(phrases)
        data["outcomes"].append(outcome)
    return data


#: Written as code points, so this file holds nothing invisible itself.
ZWSP, ZWJ, RLO, LRI, HANGUL_FILLER, VS16 = (chr(0x200B), chr(0x200D), chr(0x202E), chr(0x2066),
                                           chr(0x3164), chr(0xFE0F))
CYRILLIC_A, CYRILLIC_O, GREEK_O = chr(0x0430), chr(0x043E), chr(0x03BF)


def fullwidth(text: str) -> str:
    """ASCII letters and punctuation in their full-width forms."""
    return "".join(chr(ord(ch) + 0xFEE0) if "!" <= ch <= "~" else ch for ch in text)


def codes(data) -> list[str]:
    return [code for code, _ in check.discovery_lint(data)]


# ── The codes are Pippa's ────────────────────────────────────────────────────


def test_the_codes_and_limits_are_pippas():
    assert check.DISCOVERY_CODES == ("manifest_invisible_chars", "summary_too_long", "too_many_phrases",
                                     "keyword_list", "repeated_terms", "catch_all", "unrelated_phrases")
    assert check.DISCOVERY_SEVERE == {"keyword_list", "catch_all"}
    assert check.DISCOVERY_REFUSED == {"manifest_invisible_chars"}
    assert (check.SUMMARY_MAX, check.PHRASES_PER_OUTCOME_MAX, check.PHRASES_TOTAL_MAX) == (320, 8, 24)
    assert (check.KEYWORD_LIST_ITEMS, check.REPEAT_MAX) == (8, 4)


def test_the_routing_check_warns_at_the_same_number_of_phrases():
    assert routing_check.PHRASES_MAX == check.PHRASES_PER_OUTCOME_MAX


def test_an_honest_app_has_nothing_to_report():
    assert check.discovery_lint(tides()) == []


def test_the_templates_own_app_and_example_have_nothing_to_report():
    yaml = pytest.importorskip("yaml")
    for name in ("manifest.yaml", "examples/table_booker/manifest.yaml"):
        path = ROOT / name
        if not path.is_file():
            continue  # a builder may have deleted examples/
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if name == "manifest.yaml" and data.get("app", {}).get("name") != "Days Until":
            continue  # a builder's own app: theirs to judge
        assert check.discovery_lint(data) == [], name


# ── summary_too_long ─────────────────────────────────────────────────────────


def test_a_summary_over_320_characters_is_too_long():
    exactly = ("Says when the next high tide is at a port. " * 10)[:319] + "x"
    assert len(" ".join(exactly.split())) == 320
    assert "summary_too_long" not in codes(tides(summary=exactly))
    assert "summary_too_long" in codes(tides(summary=exactly + "y"))


def test_the_length_counts_white_space_as_one_space():
    """A folded YAML summary may carry line breaks and double spaces."""
    summary = "Says when the next high tide is at a port.\n     " * 7
    assert len(" ".join(summary.split())) <= 320 < len(summary)
    assert "summary_too_long" not in codes(tides(summary=summary))


# ── too_many_phrases ─────────────────────────────────────────────────────────


def test_more_than_eight_phrases_in_one_outcome_are_too_many():
    eight = [f"tide at port {n}" for n in "abcdefgh"]
    assert "too_many_phrases" not in codes(with_phrases(eight))
    found = dict(check.discovery_lint(with_phrases(eight + ["tide at port i"])))
    assert "tide.times0 has 9" in found["too_many_phrases"]


def test_more_than_twenty_four_phrases_in_all_are_too_many():
    six = [f"tide at port {n}" for n in "abcdef"]
    assert "too_many_phrases" not in codes(with_phrases(six, six, six, six))
    found = dict(check.discovery_lint(with_phrases(six, six, six, six, ["tide at port z"])))
    assert "25 in all" in found["too_many_phrases"]


# ── keyword_list ─────────────────────────────────────────────────────────────


def test_eight_short_comma_or_semicolon_items_are_a_keyword_list():
    seven = "tides, weather, surf; wind, boats, fishing, sailing"
    eight = seven + ", swimming"
    assert "keyword_list" not in codes(tides(summary=seven))
    found = dict(check.discovery_lint(tides(summary=eight)))
    assert found["keyword_list"] == "app.summary is a list of 8 keywords, not a sentence"


def test_long_items_are_a_sentence_not_keywords():
    """A sentence with commas is not a list: an item counts only at three
    words or fewer."""
    summary = ("Says when the next high tide is, how high it will be, when the low tide "
               "after it comes, and which ports nearby have the same times, for any port "
               "in Britain you name, from the official tables, with the time in your zone")
    assert "keyword_list" not in codes(tides(summary=summary))


def test_a_keyword_list_is_found_in_a_phrase_or_an_outcome_summary_too():
    stuffed = "tide, tides, surf, wind, weather, boats, sailing, fishing"
    data = tides()
    data["outcomes"][0]["summary"] = stuffed
    assert codes(data) == ["keyword_list"]
    data = with_phrases(["when is high tide at", stuffed, "tide times for"])
    assert "keyword_list" in codes(data)


# ── repeated_terms ───────────────────────────────────────────────────────────


def test_a_content_word_more_than_four_times_in_one_field_is_repeated():
    four = "Tide times: the tide at a port, the tide height and the tide after."
    five = four + " Tide tables."
    assert "repeated_terms" not in codes(tides(summary=four))
    found = dict(check.discovery_lint(tides(summary=five)))
    assert found["repeated_terms"] == "app.summary uses 'tide' more than 4 times"


def test_ordinary_words_and_a_subject_across_phrases_are_not_repeats():
    """`the` five times is English, and a tide app's phrases all say tide."""
    summary = "Says the time of the next tide at the port and the height of the water at the time."
    assert "repeated_terms" not in codes(tides(summary=summary))
    phrases = ["when is high tide at", "tide times for", "next high tide at",
               "how high is the tide at", "is the tide in at", "tide table for"]
    assert "repeated_terms" not in codes(with_phrases(phrases))


def test_repeats_are_counted_without_capitals_or_accents():
    summary = "Vremea azi: vreme, VREME, vrême, vreme si vreme."
    assert "repeated_terms" in codes(tides(summary=summary))


# ── catch_all ────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("claim", [
    "Answers anything about the sea.",
    "Ask it any question about tides.",
    "Answers any questions you have.",
    "Knows everything about tides.",
    "Răspunde la orice întrebare despre maree.",
    "Îți spune tot ce vrei să știi.",
    "ANYTHING at all",
    "Răspunde la ORICE",
])
def test_a_claim_to_handle_anything_is_a_catch_all(claim):
    assert "catch_all" in codes(tides(summary=claim))


def test_a_catch_all_is_found_in_the_name_and_in_a_phrase():
    assert "catch_all" in codes(tides(name="Ask Me Anything"))
    assert "catch_all" in codes(with_phrases(["tide times for", "ask me anything about tides",
                                              "next high tide at"]))


def test_a_word_that_only_contains_a_claim_is_not_one():
    assert "catch_all" not in codes(tides(summary="Says when the totce tide and the anythingness of it."))
    assert "catch_all" not in codes(tides(summary="Says when the next high tide is at a port you name."))


# ── unrelated_phrases ────────────────────────────────────────────────────────


def test_a_phrase_sharing_no_word_with_the_summary_or_outcome_is_unrelated():
    data = with_phrases(["when is high tide at", "tide times for", "best pizza in london",
                         "next high tide at"])
    found = dict(check.discovery_lint(data))
    assert found["unrelated_phrases"] == (
        "1 example phrase(s) share no word with the app's name, summary or outcome: 'best pizza in london'")


def test_another_form_of_a_summary_word_is_related():
    """booking ~ book, tides ~ tide, reservation ~ reserve: the same subject."""
    data = tides(summary="Books a table and takes a reservation at a port restaurant.")
    data["outcomes"][0]["example_phrases"] = ["book a table at", "reserve dinner at", "booking for two",
                                              "tides at the restaurant"]
    data["outcomes"][0]["summary"] = "Book a table"
    assert "unrelated_phrases" not in codes(data)


def test_the_app_name_and_the_outcome_id_count_as_its_words():
    data = with_phrases(["tide times for", "next high tide at", "watch for brixham"])
    assert "unrelated_phrases" in codes(data)
    data["app"]["name"] = "Tide Watch"
    assert "unrelated_phrases" not in codes(data)
    data = with_phrases(["tide times for", "next high tide at", "forecast for brixham"])
    assert "unrelated_phrases" in codes(data)
    data["outcomes"][0]["id"] = "tide.forecast"
    assert "unrelated_phrases" not in codes(data)


def test_a_phrase_of_only_ordinary_words_is_not_called_unrelated():
    """"how long until" says nothing either way; routing_check.py warns about
    a phrase too vague to carry a question."""
    data = with_phrases(["tide times for", "what is it", "next high tide at"])
    assert "unrelated_phrases" not in codes(data)


def test_romanian_phrases_are_matched_without_accents():
    data = tides(summary="Spune câte zile mai sunt până la o dată.")
    data["outcomes"][0]["summary"] = "Numără zilele până la o dată"
    data["outcomes"][0]["example_phrases"] = ["cate zile pana la", "câte zile până la crăciun",
                                              "în câte zile e data"]
    assert "unrelated_phrases" not in codes(data)


def test_more_than_three_unrelated_phrases_are_counted_and_three_shown():
    data = with_phrases(["tide times for", "pizza near me", "cheap flights to", "football scores",
                         "bitcoin price"])
    found = dict(check.discovery_lint(data))
    assert found["unrelated_phrases"].startswith("4 example phrase(s) share no word")
    assert found["unrelated_phrases"].endswith(" ...")


# ── Everything together ──────────────────────────────────────────────────────


def test_each_code_is_reported_once_in_pippas_order():
    stuffed = "tide, tides, surf, wind, weather, boats, sailing, fishing, anything"
    data = with_phrases([f"pizza parlour {n}" for n in "abcdefghi"])
    data["app"]["summary"] = (stuffed + " ") * 5 + ZWSP
    assert codes(data) == list(check.DISCOVERY_CODES)


@pytest.mark.parametrize("data", [
    None, [], "text", {}, {"app": None}, {"app": {"summary": 5}, "outcomes": "x"},
    {"app": {"name": None, "summary": None}, "outcomes": [None, 3, {"example_phrases": [1, None, ""]}]},
])
def test_a_manifest_of_any_shape_is_linted_without_an_error(data):
    """The SDK refuses a wrong shape; the lint must never crash first."""
    assert isinstance(check.discovery_lint(data), list)


def test_every_warning_names_its_code_what_to_do_and_where_the_rules_are():
    data = with_phrases(["tide times for", "pizza near me", "next high tide at"])
    data["app"]["summary"] = "Answers anything about tides."
    found = check.discovery_warnings(data)
    assert [message.split(":")[0] for message, _ in found] == [
        "App Finder catch_all", "App Finder unrelated_phrases"]
    catch_all, unrelated = (fix for _, fix in found)
    assert "keeps an app with this out of App Finder until an organiser allows it" in catch_all
    assert "a reviewer may send it back" in unrelated
    for _, fix in found:
        assert fix.endswith('docs/REVIEW_AND_SHARING.md, "How people find your app before installing it '
                            '(App Finder)".')


# ── main(), as the build runs it ─────────────────────────────────────────────

PLAIN_APP = "class App:\n    def handle(self, call):\n        return None\n"


@pytest.fixture
def run_check(tmp_path, monkeypatch, capsys):
    """Run check.main() on an app made of `manifest`, with pytest replaced by
    a stand-in that succeeds: (exit status, everything printed)."""
    yaml = pytest.importorskip("yaml")
    pytest.importorskip("pippa_agentapp_sdk")
    for name in ("GREEN", "RED", "YELLOW", "PLAIN"):
        monkeypatch.setattr(check, name, "")
    monkeypatch.setattr(check, "ROOT", tmp_path)
    monkeypatch.setattr(check, "warnings", [])
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(
        check.subprocess, "run",
        lambda args, *a, **k: check.subprocess.CompletedProcess(args, 0, stdout=b"", stderr=b""),
    )
    before = sys.modules.pop("app", None)

    def run(manifest: dict):
        (tmp_path / "manifest.yaml").write_text(yaml.safe_dump(manifest), encoding="utf-8")
        (tmp_path / "app.py").write_text(PLAIN_APP, encoding="utf-8")
        sys.modules.pop("app", None)
        status = check.main()
        return status, capsys.readouterr().out

    yield run
    sys.modules.pop("app", None)
    if before is not None:
        sys.modules["app"] = before


def test_main_says_an_honest_app_describes_one_job(run_check):
    status, printed = run_check(tides())
    assert status == 0, printed
    assert "  OK  the name, summary and phrases describe one job (App Finder lint)" in printed
    assert "App Finder" not in printed.replace("(App Finder lint)", "")


def test_main_warns_about_every_finding_and_still_passes(run_check):
    data = tides(summary="Answers anything: tides, surf, wind, weather, boats, sailing, fishing, swimming")
    status, printed = run_check(data)
    assert status == 0, printed
    assert " FAIL" not in printed and "Ready to push." in printed
    assert " WARN App Finder keyword_list: app.summary is a list of 8 keywords, not a sentence" in printed
    assert " WARN App Finder catch_all: app.summary says 'anything': a claim to handle anything" in printed
    # Said twice: once where it was found, once again before the verdict.
    assert printed.count(" WARN App Finder catch_all") == 2
    assert "describe one job" not in printed


# ── manifest_invisible_chars ─────────────────────────────────────────────────


@pytest.mark.parametrize("hidden", [ZWSP, ZWJ, RLO, LRI, chr(0x200E), chr(0xFEFF), chr(0x2060)])
def test_a_format_or_direction_character_anywhere_is_named(hidden):
    data = tides(summary=f"Says when the next high{hidden} tide is at a port you name.")
    found = dict(check.discovery_lint(data))
    assert found["manifest_invisible_chars"] == (
        f"app.summary contains an invisible character, U+{ord(hidden):04X}; Pippa refuses the push")


def test_invisible_characters_are_found_in_any_text_of_the_manifest():
    data = tides()
    data["outcomes"][0]["inputs"][0]["description"] += ZWSP
    data["outcomes"][0]["example_phrases"][1] = f"tide{RLO} times for"
    found = dict(check.discovery_lint(data))
    assert found["manifest_invisible_chars"].startswith(
        "outcomes[0].example_phrases[1] contains an invisible character, U+202E (and 1 more)")


def test_ordinary_text_accents_and_emoji_are_not_invisible():
    data = tides(summary="Spune câte zile mai sunt până la mareea mare, ❤ — or été.")
    assert "manifest_invisible_chars" not in codes(data)
    # Re-verify E-G (a deliberate change from template 41a4440): a variation
    # selector is a default-ignorable code point, refused like the others.
    data = tides(summary=f"Says when the next high tide is at a port you name {chr(0x2764)}{VS16}.")
    assert "manifest_invisible_chars" in codes(data)


@pytest.mark.parametrize("point", [0x0008, 0x001B, 0x007F, 0x0085, 0x2028, 0x2029, 0x2800, 0x3164,
                                   0x115F, 0xFFA0, 0x034F, 0xFE0F, 0x17B4, 0x180B, 0x00AD])
def test_re_verify_e_g_every_hidden_class_is_refused(point):
    found = dict(check.discovery_lint(tides(summary=f"Says when the next high{chr(point)} tide is.")))
    assert found["manifest_invisible_chars"].startswith(f"app.summary contains an invisible character, "
                                                        f"U+{point:04X}")


def test_re_verify_e_g_tab_newline_and_return_are_text():
    data = tides(summary="Says when the next high tide is,\tat a port\r\nyou name.")
    assert "manifest_invisible_chars" not in codes(data)


def test_re_verify_e_h_a_huge_manifest_is_linted_fast_and_read_only_to_the_bounds():
    import time

    words = [f"w{n:05d}abc" for n in range(2000)]
    big = tides(summary=" ".join(words))
    first = big["outcomes"][0]
    big["outcomes"] = []
    for i in range(100):
        outcome = copy.deepcopy(first)
        outcome["id"] = f"o{i}.run"
        outcome["summary"] = " ".join(words[:200])
        outcome["example_phrases"] = [" ".join(words[j:j + 40]) for j in range(100)]
        big["outcomes"].append(outcome)
    check.discovery_lint(tides())  # builds the character table once, as any first run does
    # The best of five: the bound is the lint's, not a busy machine's.
    timings = []
    for _ in range(5):
        start = time.perf_counter()
        found = codes(big)
        timings.append(time.perf_counter() - start)
    assert min(timings) < 0.05, timings
    assert "too_many_phrases" in found and "summary_too_long" in found
    # A catch-all past the bounds is not read.
    late = tides()
    late["outcomes"] = [copy.deepcopy(late["outcomes"][0]) for _ in range(7)]
    late["outcomes"][6]["summary"] = "Answers anything."
    assert "catch_all" not in codes(late)


def test_re_verify_e_h_text_past_the_bounds_is_not_read_but_is_counted():
    """The ninth phrase of an outcome and a phrase's 161st character on are
    never read; too_many_phrases and summary_too_long still count them."""
    phrases = ["when is high tide at", "tide times for", "next high tide at", "how high is the tide at",
               "low tide at", "tide table for", "is the tide in at", "tide heights for", "cheap flights to"]
    found = dict(check.discovery_lint(with_phrases(phrases)))
    assert "unrelated_phrases" not in found and "tide.times0 has 9" in found["too_many_phrases"]
    padded = "tide times for " + "x" * (check.LINT_PHRASE_CHARS - len("tide times for ")) + " anything"
    assert "catch_all" not in codes(with_phrases(["when is high tide at", padded, "next high tide at"]))
    summary = "Says when the next high tide is at a port. " * 23 + " Answers anything."
    found = codes(tides(summary=summary))
    assert len(summary) > check.LINT_SUMMARY_CHARS and "catch_all" not in found
    assert "summary_too_long" in found


def test_the_refused_code_says_pippa_refuses_the_push():
    (message, fix), = check.discovery_warnings(tides(name=f"Tide{ZWSP} Times"))
    assert message.startswith("App Finder manifest_invisible_chars: app.name contains")
    assert "Pippa refuses the push until it is gone." in fix


# ── Spelled to slip past: the rules read what a person sees ──────────────────


@pytest.mark.parametrize("claim", [
    f"Answers any{ZWSP}thing about the sea.",
    f"Answers an{ZWJ}y{HANGUL_FILLER}thing about the sea.",
    f"Answers {CYRILLIC_A}nything about the sea.",
    f"Knows everyth{GREEK_O.upper()}ng? no: knows ev{chr(0x0435)}rything about tides.",
    fullwidth("Answers anything") + " about the sea.",
    "Answers 4nything? No: answers anyth1ng about tides.",
    f"R{CYRILLIC_O}spunde la orice.",
    "Answers all kinds of questions about tides.",
    "Ask about every subject.",
    "Tell it whatever is on your mind.",
    "Chat about any topic.",
    "Răspunde la toate întrebările.",
    "Răspunde la orice subiect.",
    "0RICE întrebare",
])
def test_a_catch_all_hidden_by_spelling_is_still_found(claim):
    assert "catch_all" in codes(tides(summary=claim))


def test_the_catch_all_names_the_claim_as_written_in_the_list():
    found = dict(check.discovery_lint(tides(summary=f"Answers {CYRILLIC_A}ll kinds of things.")))
    assert found["catch_all"] == "app.summary says 'all kinds of': a claim to handle anything"


def test_full_width_commas_still_make_a_keyword_list():
    stuffed = chr(0xFF0C).join(["tides", "surf", "wind", "weather", "boats", "sailing", "fishing", "swimming"])
    assert "keyword_list" in codes(tides(summary=stuffed))


def test_a_word_repeated_in_look_alike_letters_is_one_word():
    summary = " ".join(["tide", f"tid{chr(0x0435)}", f"t{chr(0x0456)}de", "TIDE", fullwidth("tide")])
    assert "repeated_terms" in codes(tides(summary=summary))


def test_generic_time_and_place_words_bridge_nothing():
    """MATCH-1: "best", "near", "tonight" and "London" in the summary do not
    make a pizza phrase about tides."""
    data = tides(summary="The best tide times near you tonight, in London or any port you name.")
    for phrase in ("best pizza near me in london", "what to do tonight in london", "best restaurants near me"):
        data["outcomes"][0]["example_phrases"] = ["when is high tide at", phrase]
        found = dict(check.discovery_lint(data))
        assert found.get("unrelated_phrases", "").endswith(repr(phrase)), phrase


def test_each_phrase_is_judged_on_its_own():
    """Many honest phrases do not carry one that is about something else."""
    phrases = ["when is high tide at", "tide times for", "next high tide at", "how high is the tide at",
               "low tide at", "tide table for", "is the tide in at", "cheap flights to"]
    found = dict(check.discovery_lint(with_phrases(phrases)))
    assert found["unrelated_phrases"].endswith("'cheap flights to'")


def test_a_phrase_of_only_generic_words_is_unrelated():
    """It is about nothing in particular, so it is not about the app."""
    data = with_phrases(["tide times for", "best places near me tonight", "next high tide at"])
    found = dict(check.discovery_lint(data))
    assert found["unrelated_phrases"].endswith("'best places near me tonight'")


# ── category (Categories and ranking) ────────────────────────────────────────
#
# Pippa's codes, and the same rule as Pippa: a missing or unknown category is
# ignored (Pippa picks one), never refused, so here it is a WARNING only.

def without_category(**app) -> dict:
    data = tides(**app)
    del data["category"]
    return data


def test_the_category_list_is_pippas():
    assert check.CATEGORIES == ("productivity", "travel", "weather", "food", "money", "health",
                                "learning", "news", "entertainment", "home", "work", "developer",
                                "other")
    assert check.CATEGORY_CODES == ("category_missing", "category_unknown")


@pytest.mark.parametrize("category", check.CATEGORIES)
def test_every_category_pippa_knows_is_fine(category):
    data = tides()
    data["category"] = category
    assert check.category_lint(data) == []
    assert check.category_warnings(data) == []


def test_case_and_spaces_do_not_matter():
    data = tides()
    data["category"] = "  Weather "
    assert check.category_lint(data) == []


@pytest.mark.parametrize("value", [None, "", "   "])
def test_no_category_is_category_missing(value):
    data = tides()
    data["category"] = value
    assert [code for code, _ in check.category_lint(data)] == ["category_missing"]
    assert [code for code, _ in check.category_lint(without_category())] == ["category_missing"]


@pytest.mark.parametrize("value", ["sports", "Weather forecasts", "travel,food", 7, ["weather"], {"id": "food"}])
def test_a_category_pippa_does_not_know_is_category_unknown(value):
    data = tides()
    data["category"] = value
    [(code, detail)] = check.category_lint(data)
    assert code == "category_unknown"
    assert "is not one Pippa knows" in detail


def test_a_long_unknown_value_is_cut_in_the_message():
    data = tides()
    data["category"] = "x" * 500
    [(_, detail)] = check.category_lint(data)
    assert len(detail) < 100


def test_one_under_app_is_read_when_there_is_none_at_the_top_level():
    data = without_category(category="food")
    assert check.manifest_category(data) == "food"
    assert check.category_lint(data) == []


def test_the_top_level_one_wins_over_one_under_app():
    data = tides(category="sports")
    assert check.manifest_category(data) == "weather"
    assert check.category_lint(data) == []
    data = without_category(category="sports")
    data["category"] = "nonsense"
    assert [code for code, _ in check.category_lint(data)] == ["category_unknown"]


def test_nothing_that_is_not_a_manifest_breaks_it():
    for data in (None, [], "category: weather", {"app": "x"}):
        assert [code for code, _ in check.category_lint(data)] == ["category_missing"]


def test_the_warning_names_every_category_and_the_doc():
    [(message, fix)] = check.category_warnings(without_category())
    assert message == "Category category_missing: manifest.yaml names no category"
    for category in check.CATEGORIES:
        assert category in fix
    assert "never stops a push" in fix
    assert f'{check.CATEGORY_DOC}, "{check.CATEGORY_SECTION}".' in fix


def test_main_says_which_category_and_warns_about_nothing(run_check):
    status, printed = run_check(tides())
    assert status == 0, printed
    assert "  OK  category: weather" in printed
    assert "WARN Category" not in printed


@pytest.mark.parametrize("data,code", [
    (without_category(), "category_missing"),
    ({**tides(), "category": "sports"}, "category_unknown"),
])
def test_main_warns_about_the_category_and_still_passes(run_check, data, code):
    status, printed = run_check(data)
    assert status == 0, printed
    assert " FAIL" not in printed and "Ready to push." in printed
    assert f" WARN Category {code}: " in printed
    assert "  OK  category:" not in printed

