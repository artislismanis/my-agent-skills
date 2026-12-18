"""Tests for the docs lint, sweep and index script."""

import datetime as dt
import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/docs_tool.py"
_SPEC = importlib.util.spec_from_file_location("docs_tool", SCRIPT)
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

NOW = dt.datetime(2026, 12, 17, tzinfo=dt.UTC)
ROOT_INDEX = '---\nokf_version: "0.3"\ntitle: "t docs"\ndescription: "Test docs."\n---\n\n# Old\n'


def page(kind="How-to", status="draft", extra="", body="Text.\n"):
    """Build a page.

    Returns:
        The page text.

    """
    return (
        f'---\ntype: {kind}\ntitle: "A page"\ndescription: "One line."\n'
        f"status: {status}\n{extra}---\n\n{body}"
    )


@pytest.fixture
def docs(tmp_path):
    """Provide a valid bundle of one how-to page.

    Returns:
        The docs root.

    """
    root = tmp_path / "docs"
    (root / "how-to").mkdir(parents=True)
    (root / "index.md").write_text(ROOT_INDEX)
    (root / "how-to/a.md").write_text(page())
    (root / "how-to/index.md").write_text(
        "# How-to guides\n\n* [A page](a.md) - One line.\n"
    )
    return root


def test_a_valid_bundle_has_no_faults(docs):
    """A valid bundle has no faults."""
    assert tool.lint(docs) == []


@pytest.mark.parametrize(
    ("text", "fault"),
    [
        ("No frontmatter.\n", "no frontmatter"),
        (page(kind="Playbook"), "unknown type"),
        (page(status="done"), "unknown status"),
        (page().replace('description: "One line."\n', ""), "missing `description`"),
        (page(extra="type: How-to\n"), "key given twice"),
        (page(extra="tags: [a, b, c, d, e, f]\n"), "five at most"),
        (page(extra='verified: { by: "human:sam" }\n'), "each `verified` entry"),
        (
            page(extra='verified: { by: "human:sam", at: "2026-01-01" }\n'),
            "without `stale_after`",
        ),
        (page(extra="superseded_by: b.md\n"), "without `status: deprecated`"),
        (page(status="deprecated", extra="superseded_by: gone.md\n"), "missing page"),
        (page(extra="generated: { by: me }\n"), "`generated` needs"),
    ],
)
def test_lint_names_each_fault(docs, text, fault):
    """Lint names each fault."""
    (docs / "how-to/a.md").write_text(text)
    assert any(fault in line for line in tool.lint(docs))


def test_lint_finds_a_page_missing_from_its_index(docs):
    """Lint finds a page missing from its index."""
    (docs / "how-to/b.md").write_text(page())
    assert any(
        "b.md: missing from docs/how-to/index.md" in line for line in tool.lint(docs)
    )


def test_lint_finds_a_duplicate_adr_number(docs):
    """Lint finds two ADRs with one number."""
    adr = docs / "explanation/adr"
    adr.mkdir(parents=True)
    for name in ("0003-a.md", "0003-b.md"):
        (adr / name).write_text(
            page(kind="Decision", extra="x-repo-docs-paths: [src/]\n")
        )
    tool.index(docs)
    assert any("ADR number 0003" in line for line in tool.lint(docs))


def test_index_rebuilds_every_folder_and_keeps_the_bundle_frontmatter(docs):
    """Index rebuilds each folder and keeps the bundle frontmatter."""
    (docs / "reference").mkdir()
    (docs / "reference/r.md").write_text(page(kind="Reference"))
    tool.index(docs)
    root = (docs / "index.md").read_text()
    assert root.startswith('---\nokf_version: "0.3"')
    assert "# Reference\n\n* [A page](reference/r.md) - One line." in root
    assert "# Old" not in root
    assert (
        docs / "reference/index.md"
    ).read_text() == "# Reference\n\n* [A page](r.md) - One line.\n"
    assert tool.lint(docs) == []
    assert tool.index(docs) == []


def test_sweep_sorts_pages_by_what_they_need(docs):
    """Sweep sorts pages by what they need."""
    pages = {
        "changed.md": page(
            status="stable",
            extra='generated: { by: a/b, at: "2026-11-20T10:00:00Z" }\n'
            'verified: { by: "human:sam", at: "2026-11-01T10:00:00Z" }\n'
            'stale_after: "2027-05-01"\n',
        ),
        "due.md": page(
            status="stable",
            extra='verified: { by: "human:sam", at: "2026-01-01" }\nstale_after: "2026-07-01"\n',
            body="See [gone](gone.md).\n\n```\n[not a link](nope.md)\n```\n",
        ),
        "plain.md": page(status="stable"),
    }
    for name, text in pages.items():
        (docs / "how-to" / name).write_text(text)
    tool.index(docs)
    found = tool.sweep(docs, NOW)
    assert any("changed.md" in i for i in found["Changed since verified"])
    assert any("due.md" in i for i in found["Past review"])
    assert any("plain.md" in i for i in found["Stable, unverified"])
    assert found["Broken link"] == [
        "docs/how-to/due.md: links to gone.md, which does not exist"
    ]


def test_a_repo_sets_its_own_review_periods(docs):
    """A repo sets its own review periods."""
    (docs / "index.md").write_text(
        ROOT_INDEX.replace(
            "---\n\n", "x-repo-docs-review-months: { How-to: 3 }\n---\n\n"
        )
    )
    assert tool._review_months(docs)["How-to"] == 3
    assert tool._review_months(docs)["Reference"] == 6


def test_the_cli_fails_on_a_fault(docs, capsys):
    """The command exits 1 on a fault."""
    (docs / "how-to/a.md").write_text("No frontmatter.\n")
    assert tool.main(["lint", "--root", str(docs)]) == 1
    assert "no frontmatter" in capsys.readouterr().out


@pytest.mark.parametrize(
    "extra",
    [
        "",
        'verified: { by: "human:sam", at: "2026-01-01T00:00:00Z" }\nstale_after: "2026-07-01"\n',
        'verified:\n  - { by: "human:sam", at: "2026-01-01T00:00:00Z" }\n',
    ],
)
def test_verify_adds_a_check_and_its_review_date(docs, extra):
    """Verify adds a check and the review date, keeping earlier checks."""
    target = docs / "how-to/a.md"
    target.write_text(page(extra="x-team-owner: data\n" + extra))
    due = tool.verify(target, "human:ann", docs, NOW)
    meta = tool.read(target).meta
    assert due == "2027-06-17T00:00:00Z"
    assert meta["x-team-owner"] == "data"
    assert [e["by"] for e in meta["verified"]][-1] == "human:ann"
    assert len(meta["verified"]) == (2 if "human:sam" in extra else 1)
    assert tool.lint(docs) == []


def test_verify_refuses_an_id_that_is_not_a_person(docs):
    """Verify refuses an id that is not a person."""
    with pytest.raises(ValueError, match="human:<id>"):
        tool.verify(docs / "how-to/a.md", "team:data", docs, NOW)
