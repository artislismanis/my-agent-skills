"""The output style restates the skill's rules, since a style cannot load a skill."""

import difflib
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[3]
STYLE = PLUGIN / "output-styles/say-less.md"
SKILL = PLUGIN / "skills/prose/SKILL.md"


def _lines(path: Path) -> list[str]:
    return [
        line.strip() for line in path.read_text().splitlines() if len(line.strip()) > 40
    ]


def test_a_rule_in_both_files_reads_the_same_in_both():
    """A rule in both files reads the same in both."""
    skill = _lines(SKILL)
    drifted = []
    for line in _lines(STYLE):
        if line in skill:
            continue
        match = difflib.get_close_matches(line, skill, n=1, cutoff=0.9)
        if match:
            drifted.append(f"style: {line}\nskill: {match[0]}")
    assert not drifted, "Edit both copies of each rule:\n\n" + "\n\n".join(drifted)


@pytest.mark.parametrize(
    "rule",
    [
        "Check every option before you offer it, not only your pick. "
        "Leave out one that can't start today.",
        "Do each check yourself. Never hand the user a check that you can run.",
        "Say what the change is for and what it could break. Then say what it unblocks.",
        "Take each figure and status from a command you ran for this reply.",
        'Say what kind of thing a number is, such as "work item #12" or "PR 34".',
        "Use one number for one thing in a reply.",
    ],
)
def test_both_files_hold_the_rule(rule):
    """Both files hold the rule, word for word."""
    for path in (STYLE, SKILL):
        assert f"- {rule}" in path.read_text().splitlines(), path
