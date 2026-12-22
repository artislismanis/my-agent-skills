"""What goes to the prose reviewer, and how the reviewer works."""

import json
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[3]
SENT = ("repo", "PR ", "commit", "tickets", "posts")
SKIPPED = ("scratchpad", "~/.local/state", "~/.cache")


def _read(name: str) -> str:
    return (PLUGIN / name).read_text()


def _scope() -> tuple[str, str]:
    section = _read("skills/prose/SKILL.md").split("### What goes to the reviewer")[1]
    lead = "Send the `say-less:prose-review` agent other prose"
    skipped, sent = section.split("\n## ")[0].split(lead)
    return sent, skipped


def test_skill_names_what_goes_to_the_reviewer():
    """The skill names each kind of prose it sends."""
    sent, _ = _scope()
    assert [word for word in SENT if word.lower() not in sent.lower()] == []


def test_skill_names_what_skips_the_reviewer():
    """The skill names each place it skips."""
    _, skipped = _scope()
    assert [path for path in SKIPPED if path.lower() not in skipped.lower()] == []


def test_skill_checks_the_path_before_the_kind():
    """A PR draft in a skipped folder stays out."""
    _, skipped = _scope()
    assert "check the path of the file first" in skipped
    assert "a draft of a PR description too" in skipped


@pytest.mark.parametrize(
    "rule",
    [
        "do not run the checker again",
        "With no output passed in, run it yourself",
        "Load a reference file only when a finding needs it",
        "over 100 lines with a diff, read the whole file once",
        "Read aloud only the changed lines",
        "Report any sentence you had to read twice, changed or not",
    ],
)
def test_agent_prompt_holds_the_speed_rule(rule):
    """The agent prompt holds each rule that saves turns."""
    assert rule in _read("agents/prose-review.md")


@pytest.mark.parametrize(
    "text",
    [
        lambda: _read("agents/prose-review.md").split("\n---")[0],
        lambda: _read("README.md").split("- `reviewer` has Claude")[1].split("\n\n")[0],
        lambda: (
            _read("skills/set-up/SKILL.md").split("| `reviewer` |")[1].split("\n")[0]
        ),
        lambda: json.loads(_read(".claude-plugin/plugin.json"))["userConfig"][
            "reviewer"
        ]["description"],
    ],
    ids=["agent", "readme", "set-up", "plugin"],
)
def test_summary_agrees_with_the_skill(text):
    """Each short account of the reviewer names the same kinds and places."""
    summary = text()
    assert [
        word for word in (*SENT, *SKIPPED) if word.lower() not in summary.lower()
    ] == []
