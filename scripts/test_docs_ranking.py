"""Tests for the template's own docs about categories and ranking: that they
give the category list scripts/check.py knows, the score formula, its weights,
the badge thresholds and the anti-gaming rules exactly as Pippa computes them
(the runtime's ranking formula, Phase 5 DESIGN section 4), and that the lint
they describe is the lint scripts/check.py runs.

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
HEADING = f"## {check.CATEGORY_SECTION}"


def ranking_section() -> str:
    return docs._raw_section(REVIEW, f"{docs.NL}{HEADING}{docs.NL}", r"^## ")


def test_the_section_check_py_names_is_in_the_review_doc_before_suspension():
    assert check.CATEGORY_DOC == REVIEW
    text = docs._read(REVIEW)
    assert f"{docs.NL}{HEADING}{docs.NL}" in text
    finder = text.index(f"## {check.DISCOVERY_SECTION}")
    assert finder < text.index(HEADING) < text.index("## Suspension")


def test_every_link_to_the_section_reaches_it():
    anchor = re.sub(r"[^a-z0-9 -]", "", check.CATEGORY_SECTION.lower()).replace(" ", "-")
    links = re.findall(r"\]\(#([a-z0-9-]+)\)", docs._read(REVIEW))
    assert anchor in links
    assert [link for link in links if "categor" in link] == [anchor] * links.count(anchor)


def test_the_category_table_is_check_pys_list_in_order():
    rows = re.findall(r"^\| `([a-z]+)` \|", ranking_section(), flags=re.MULTILINE)
    assert tuple(rows) == check.CATEGORIES


def test_the_manifest_example_in_the_section_lints_clean():
    yaml = pytest.importorskip("yaml")
    blocks = [yaml.safe_load(block) for block in docs._code_blocks(ranking_section())
              if block.startswith("category:")]
    assert blocks == [{"category": "weather"}]
    assert check.category_lint(blocks[0]) == []


#: The weights, as the table gives them: Pippa's defaults (DESIGN section 4).
WEIGHTS = {
    "Store rating": 25, "Answer satisfaction": 15, "Success": 15, "Active users": 15,
    "Installs": 10, "Retention": 10, "Runs": 5, "Trend": 5,
}


def test_the_weights_table_has_every_part_and_they_add_up_to_100():
    rows = dict(re.findall(r"^\| ([A-Z][a-z ]+) \| (\d+)% \|", ranking_section(), flags=re.MULTILINE))
    assert {name: int(value) for name, value in rows.items()} == WEIGHTS
    assert sum(WEIGHTS.values()) == 100


#: What the review doc must say about categories and ranking, as it says it.
#: Every number here is the runtime's default; change both together.
PROMISES = {
    # categories
    "manifest line": "Set it with a top-level line in manifest.yaml, next to app_author_name",
    "created by me wins": "and that choice wins over the manifest",
    "admins can adjust": "Pippa Labs can move an app that is in the wrong category, and an admin's choice wins over both.",
    "never refused": "A wrong value is never a reason to refuse a push",
    "auto category": "Pippa picks the nearest one itself from your app's description",
    # ratings
    "smileys": "Ratings are smileys, 1 to 4: 😞 Bad, 🙁 Not good, 🙂 Good, 😀 Great.",
    "installed and used": "Only someone who has installed the app AND used it can rate it.",
    "one per person": "Each person has one rating per app, which they can change (up to 10 times a day)",
    "tied to version": "it is tied to the version they used last",
    "chat sample": "always after the first answer of your app in a conversation, and after a sample of later ones (15% of them)",
    "no self rating": "Its builder (and the other members of the account that owns it), its testers and former testers, and Pippa staff are refused.",
    "comment limit": "an optional comment of up to 280 characters",
    "no links": "may not hold a link, a web address, an email address or a phone number",
    "anonymous": "A Pippa user · v0.2.0 · Dec 2026",
    "no reply": "and you cannot reply to them",
    # the score
    "window": "worked out again every 10 minutes",
    "90 days": "It looks at the last 90 days.",
    "counted only": "use by people other than the app's builder, its testers and Pippa staff, from accounts that are not suspicious",
    "formula": "The score is 100 × the weighted average of the eight parts.",
    "log scale": "compared with the busiest app on a logarithmic scale",
    "success": "finished without an error, a timeout or a limit",
    "active split": "the last 7 days count 60% and the last 30 days 40%",
    "runs cap": "at most 3 per person per day",
    "bayesian": "A few ratings cannot swing it.",
    "rating prior": "(0.70 when too few have; a smiley score of s counts as (s − 1) / 3, so 1 is 0 and 4 is 1), and that start counts as 8 ratings",
    "satisfaction prior": "Answer satisfaction starts at 0.75, counting as 15 answer ratings.",
    "success prior": "Success starts at 92%, counting as 20 runs.",
    "retention prior": "Retention starts at 10% uninstalls, counting as 10 installs.",
    "versions": "A rating of the version everybody gets now weighs 1, one of the version before 0.5, and one of an older version 0.25.",
    "decay": "A rating loses half its weight every 120 days.",
    "new boost": "For its first 14 days after its first approval, and only while it has fewer than 5 counted ratings, an app gets up to 8 extra points, shrinking to 0 by day 14, and shows New.",
    "min shown": "The average rating appears from 5 counted ratings",
    "satisfaction shown": "answer satisfaction from 10 answer ratings",
    "labels": '"10+", "50+", "100+", "500+", "1k+" or "5k+" (nothing under 10)',
    "distribution": "the spread of your ratings appears from 3 raters",
    # badges
    "popular": "Popular: at least 20 active users in the last 30 days, and among the top 10% of apps.",
    "highly rated": "Highly rated: at least 10 counted ratings, a store rating of at least 0.80 (about 3.4 out of 4), and, if it has answer ratings, an answer satisfaction of at least 0.70.",
    "trending": "Trending: at least 10 active users in the last 7 days, and at least 50% more than in the 7 days before.",
    # anti-gaming
    "own use": "Your own use never counts.",
    "new accounts": "A rating or install from an account Pippa first saw less than 7 days ago weighs 0.2.",
    "bursts": "More than 5 ratings of one app within an hour, or more than 3 times its usual number in an hour, weigh 0.2 each",
    "one run": "A rater who used the app once weighs 0.7.",
    "churn": "Installing and uninstalling again and again counts once in 30 days.",
    "no paid placement": "No paid or boosted placement.",
    "alerts": "(by 0.15 or more between the last 14 days and the 14 before)",
    # Created by me
    "insights totals": "It is all totals: no name and no person is ever shown",
}


@pytest.mark.parametrize("name", sorted(PROMISES))
def test_the_review_doc_says_it(name):
    assert PROMISES[name] in docs._plain(ranking_section()), f"{REVIEW} no longer says: {name}"


def test_app_finder_points_at_the_same_score():
    finder = docs._plain(docs._raw_section(REVIEW, f"{docs.NL}## {check.DISCOVERY_SECTION}{docs.NL}", r"^## "))
    assert "then by their quality score, the same score the store sorts by" in finder


def test_the_troubleshooting_entry_quotes_check_py_word_for_word():
    text = docs._read("docs/TROUBLESHOOTING.md")
    printed = []
    for message, fix in check.category_warnings({"app": {}}):
        printed.append(f" WARN {message}")
        printed.extend(f"       {line}".rstrip() for line in fix.splitlines())
    assert "\n".join(printed) in text
    assert "## `WARN Category <code>: ...`" in text
    assert "## My app has no rating, or no number, in the store" in text


def test_the_template_manifests_name_a_category_pippa_knows():
    yaml = pytest.importorskip("yaml")
    for name in ("manifest.yaml", "examples/table_booker/manifest.yaml"):
        data = yaml.safe_load(docs._read(name))
        assert "category" in data, name
        assert check.category_lint(data) == [], name
    assert "Categories and ranking" in docs._read("manifest.yaml")


def test_claude_md_step_1_picks_a_category():
    text = docs._section("CLAUDE.md", "### 3. Fill in what you can work out", r"^### ")
    assert "Then pick the app's category" in docs._plain(text)
    for category in check.CATEGORIES:
        assert category in text, category


def test_the_readme_and_the_guide_mention_the_category_and_the_score():
    readme = docs._read("README.md")
    assert "### Where it is listed: category and ranking" in readme
    assert "WARN Category <code>" in readme
    for name in ("README.md", "docs/builder-guide.html"):
        plain = docs._plain(docs._read(name))
        assert "Categories and ranking" in plain, name
        assert "nobody can pay for a better place" in plain, name
