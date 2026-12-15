"""Tests for the template's own docs about App Finder: that they say how
suggestions work, what review refuses, and that the lint they describe is the
lint scripts/check.py runs.

NOT a test of your app, and it never runs in your repository: it checks the
template's docs, and in a builder's repository the docs are theirs to change.
It runs only in Pippa-Labs/pippa-hack-template and pippa-hack-template-public
(or anywhere with PIPPA_TEMPLATE_DOCS_TESTS=1).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check  # noqa: E402
import test_docs_ai as docs  # noqa: E402  (the same reading helpers, the same rule for when to run)

ROOT = docs.ROOT
pytestmark = docs.pytestmark

REVIEW = "docs/REVIEW_AND_SHARING.md"
HEADING = f"## {check.DISCOVERY_SECTION}"


def app_finder_section() -> str:
    return docs._raw_section(REVIEW, f"{docs.NL}{HEADING}{docs.NL}", r"^## ")


def test_the_section_check_py_names_is_in_the_review_doc():
    assert check.DISCOVERY_DOC == REVIEW
    assert f"{docs.NL}{HEADING}{docs.NL}" in docs._read(REVIEW)


def test_every_link_to_the_section_reaches_it():
    anchor = re.sub(r"[^a-z0-9 -]", "", check.DISCOVERY_SECTION.lower()).replace(" ", "-")
    links = re.findall(r"\]\(#([a-z0-9-]+)\)", docs._read(REVIEW))
    finder_links = [link for link in links if "app-finder" in link]
    assert finder_links and set(finder_links) == {anchor}


#: What the review doc must say about App Finder, as it says it.
PROMISES = {
    "only approved public": "Only approved, public apps.",
    "never private": "or anybody's private app",
    "never installed": "An app the person has already installed is never suggested",
    "matched on": "the app's name and summary, and each outcome's summary and example_phrases",
    "precision first": "Precision first. Pippa would rather suggest nothing than the wrong app.",
    "no paid placement": "No paid or boosted placement.",
    "ranked by quality": "Apps are ranked by how well they fit the message, then by their quality score, "
                         "the same score the store sorts by",
    "consent": "Nothing reaches your app before the person agrees.",
    "builder counts": "Suggested by App Finder N · installed from a suggestion M",
    "k-anonymity": "counts other people only on days when at least three different people saw it",
    "auto-excluded": "also keeps the app out of App Finder",
    "never stops a push": "None of them stops a push.",
    "still works": "your app still works for everybody who installs it",
}


@pytest.mark.parametrize("name", sorted(PROMISES))
def test_the_review_doc_says_it(name):
    assert PROMISES[name] in docs._plain(app_finder_section()), f"{REVIEW} no longer says: {name}"


def test_the_review_doc_says_what_review_refuses_and_names_the_check():
    text = docs._section(REVIEW, "### What review refuses", r"^##")
    for phrase in ("honest description", "no keyword lists, no claims to handle anything",
                   "A keyword list", "A catch-all claim", "Phrases for jobs the app does not do",
                   '"orice", "tot ce"'):
        assert phrase in text, phrase


def test_the_lint_table_lists_every_code_check_py_reports():
    table = app_finder_section()
    rows = re.findall(r"^\| `([a-z_]+)` \|", table, flags=re.MULTILINE)
    assert tuple(rows) == check.DISCOVERY_CODES
    for number in (str(check.SUMMARY_MAX), str(check.PHRASES_PER_OUTCOME_MAX),
                   str(check.PHRASES_TOTAL_MAX), str(check.KEYWORD_LIST_ITEMS), str(check.REPEAT_MAX)):
        assert number in table, number


def test_the_bad_example_trips_what_the_doc_says_and_the_good_one_nothing():
    yaml = pytest.importorskip("yaml")
    blocks = [yaml.safe_load(block) for block in docs._code_blocks(app_finder_section())
              if block.startswith("app:")]
    assert len(blocks) == 2, "the section has one bad and one good example"
    bad, good = blocks
    codes = [code for code, _ in check.discovery_lint(bad)]
    assert codes == ["keyword_list", "catch_all", "unrelated_phrases"]
    assert "It trips `keyword_list`, `catch_all` and `unrelated_phrases`." in app_finder_section()
    assert check.discovery_lint(good) == []
    assert " by " not in f" {good['app']['summary']} ".lower()


def test_the_troubleshooting_entry_quotes_check_py_word_for_word():
    text = docs._read("docs/TROUBLESHOOTING.md")
    printed = []
    for message, fix in check.discovery_warnings({"app": {"summary": "Answers anything about tides."}}):
        printed.append(f" WARN {message}")
        printed.extend(f"       {line}".rstrip() for line in fix.splitlines())
    assert "\n".join(printed) in text
    assert "## `WARN App Finder <code>: ...`" in text


def test_the_journey_of_a_question_has_the_app_finder_branch():
    text = docs._read("docs/HOW_PIPPA_APPS_WORK.md")
    assert "App Finder may suggest an<br/>approved app they have not<br/>installed" in text
    plain = docs._plain(text)
    assert "Your app is never sent the message because of a suggestion." in plain
    assert check.DISCOVERY_SECTION in plain


def test_claude_md_step_3_says_what_never_to_write():
    text = docs._section("CLAUDE.md", f"{docs.NL}## Step 3 — Build an app Pippa will actually use{docs.NL}",
                         r"^## ")
    for phrase in ("Describe one job honestly: App Finder reads it too",
                   "It is precision-first, and there is no paid or boosted placement",
                   "A keyword list", "A catch-all claim", '"orice", "tot ce" and "toate întrebările"',
                   "Invisible characters",
                   "Phrases for jobs the app does not do", "honest description",
                   "Five to eight per outcome", "Created by me"):
        assert phrase in text, phrase
    # Raw: the reader's view drops "<code>" as if it were a tag.
    assert "`WARN App Finder <code>`" in docs._raw_section(
        "CLAUDE.md", f"{docs.NL}## Step 3 — Build an app Pippa will actually use{docs.NL}", r"^## ")


def test_claude_md_no_longer_says_nothing_checks_for_by():
    assert "nothing checks for it" not in docs._read("CLAUDE.md")


def test_the_readme_the_guide_and_the_manifest_mention_app_finder():
    for name in ("README.md", "docs/builder-guide.html", "manifest.yaml"):
        assert "App Finder" in docs._read(name), name
    readme = docs._plain(docs._read("README.md"))
    assert "nobody can pay to be suggested" in readme
    assert "### And for people who haven't installed it: App Finder" in docs._read("README.md")


def test_no_doc_still_says_five_to_ten_phrases():
    for name in ("CLAUDE.md", "README.md", "docs/TROUBLESHOOTING.md", "docs/IDEAS.md",
                 "scripts/check.py", "scripts/routing_check.py"):
        assert not re.search(r"[Ff]ive to\s+ten", docs._read(name)), name


def test_the_lint_table_names_every_catch_all_term_and_the_generic_words():
    table = check._bare(app_finder_section())
    # "any questions" is "any question" with an s, and needs no row of its own.
    missing = [term for term in check.CATCH_ALL_TERMS
               if f'"{term}"' not in table and term != "any questions"]
    assert not missing, missing
    for word in ("today", "tonight", "near", "best", "london"):
        assert f'"{word}"' in table and word in check.GENERIC_WORDS, word
    assert "judges each phrase on its own" in docs._plain(app_finder_section())


def test_claude_md_and_the_readme_mention_invisible_characters():
    assert "manifest_invisible_chars" in docs._read("CLAUDE.md")
    assert "invisible characters" in docs._read("README.md")


def test_the_review_doc_says_what_counts_as_invisible_and_how_far_the_lint_reads():
    text = docs._plain(app_finder_section())
    for phrase in ("a variation selector (the invisible one many phones put after an emoji)",
                   "a control character other than tab and new line",
                   f"It reads the first {check.LINT_OUTCOMES} outcomes, the first "
                   f"{check.LINT_PHRASES_PER_OUTCOME} phrases of each and {check.LINT_PHRASES} in all",
                   f"the first {check.LINT_PHRASE_CHARS} characters of a phrase, {check.LINT_SUMMARY_CHARS} "
                   f"of a summary and {check.LINT_NAME_CHARS} of a name"):
        assert phrase in text, phrase
