"""Cases for the three hooks and the settings they read."""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from random import Random
from types import SimpleNamespace
from typing import ClassVar

import pytest

HOOKS = Path(__file__).resolve().parent.parent

LOAD = {
    "type": "assistant",
    "message": {
        "role": "assistant",
        "content": [
            {
                "type": "tool_use",
                "id": "t1",
                "name": "Skill",
                "input": {"skill": "say-less:prose"},
            },
        ],
    },
}


def result(*, error: bool = False) -> dict:
    """Build the transcript entry for the result of the Skill call in `LOAD`.

    Returns:
        The entry.

    """
    block = {"type": "tool_result", "tool_use_id": "t1", "content": "Launching"}
    if error:
        block["is_error"] = True
    return {"type": "user", "message": {"role": "user", "content": [block]}}


LOADED = result()
CHAT = {
    "type": "user",
    "message": {"role": "user", "content": [{"type": "text", "text": "edit the docs"}]},
}


BASH_CALL = {
    "type": "assistant",
    "message": {
        "role": "assistant",
        "content": [
            {"type": "tool_use", "id": "t2", "name": "Bash", "input": {"command": "git status"}}
        ],
    },
}


def slash(name: str) -> dict:
    """Build a transcript entry for one slash command the user typed.

    Returns:
        The entry.

    """
    text = f"<command-message>{name}</command-message>\n<command-name>/{name}</command-name>"
    return {"type": "user", "message": {"role": "user", "content": text}}


SLASH = slash("say-less:prose")
SLASH_BLOCKS = {
    "type": "user",
    "message": {
        "role": "user",
        "content": [{"type": "text", "text": SLASH["message"]["content"]}],
    },
}
QUOTED_SLASH = {
    "type": "assistant",
    "message": {
        "role": "assistant",
        "content": [{"type": "text", "text": SLASH["message"]["content"]}],
    },
}


def skill_call(name: str) -> dict:
    """Build a transcript entry for one Skill call.

    Returns:
        The entry.

    """
    entry = json.loads(json.dumps(LOAD))
    entry["message"]["content"][0]["input"]["skill"] = name
    return entry


def write_jsonl(path: Path, *entries: dict, tail: str = "") -> Path:
    """Write a transcript of the given entries.

    Returns:
        The path written.

    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(e) + "\n" for e in entries) + tail)
    return path


def run(hook: str, payload: dict | str, project: Path, **options: str):
    """Run one hook as Claude Code would.

    Returns:
        The finished process.

    """
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_")}
    env["CLAUDE_PROJECT_DIR"] = str(project)
    # `tmp_path` follows `TMPDIR`, which can sit in a skipped folder of the real home.
    env["HOME"] = str(project.parent / "home")
    env.update({f"CLAUDE_PLUGIN_OPTION_{k.upper()}": v for k, v in options.items()})
    stdin = payload if isinstance(payload, str) else json.dumps(payload)
    return subprocess.run(
        [sys.executable, str(HOOKS / hook)],
        input=stdin,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


@pytest.fixture
def project(tmp_path):
    """Provide an empty project directory.

    Returns:
        The directory.

    """
    root = tmp_path / "project"
    root.mkdir()
    return root


def set_project(project: Path, **settings: object) -> None:
    """Write the project settings file."""
    (project / ".claude").mkdir(exist_ok=True)
    (project / ".claude/say-less.json").write_text(json.dumps(settings))


class TestGuard:
    """The skill-load gate under `enforce`."""

    @staticmethod
    def gate(project, transcript, tool="Write", command="", agent="", **options):
        """Run the gate on one call.

        Returns:
            The exit code of the hook.

        """
        payload = {
            "transcript_path": str(transcript),
            "tool_name": tool,
            "tool_input": {"command": command, "file_path": str(project / "a.md")},
        }
        if agent:
            payload["agent_id"] = agent
        options.setdefault("hook_mode", "enforce")
        return run("guard_prose_style.py", payload, project, **options).returncode

    @pytest.mark.parametrize(
        ("entries", "tail", "want"),
        [
            ([CHAT], "", 2),
            ([skill_call("jira-workflow"), LOADED], "", 2),
            ([LOAD, LOADED], "", 0),
            ([skill_call("prose"), LOADED], "", 0),
            ([LOAD, LOADED], '{"type":"assistant","message":{"role":"assis', 0),
            ([LOAD], "", 0),
            ([LOAD, CHAT], "", 2),
            ([LOAD, BASH_CALL], "", 0),
            ([skill_call("jira-workflow")], "", 2),
            ([LOAD, result(error=True)], "", 2),
            ([SLASH], "", 0),
            ([SLASH_BLOCKS], "", 0),
            ([QUOTED_SLASH], "", 2),
            ([slash("say-less:other")], "", 2),
        ],
    )
    def test_reads_the_load(self, project, tmp_path, entries, tail, want):
        """Reads the load."""
        transcript = write_jsonl(tmp_path / "t.jsonl", *entries, tail=tail)
        assert self.gate(project, transcript) == want

    def test_a_quoted_path_is_no_load(self, project, tmp_path):
        """A quoted path is no load."""
        diff = (
            "+if grep -qE 'Base directory for this skill: .*/skills/prose'\n"
            "diff --git a/skills/prose/SKILL.md b/skills/prose/SKILL.md\n"
        )
        entry = {
            "type": "user",
            "message": {
                "role": "user",
                "content": [
                    {"type": "tool_result", "tool_use_id": "t3", "content": diff}
                ],
            },
        }
        transcript = write_jsonl(tmp_path / "t.jsonl", entry)
        assert self.gate(project, transcript) == 2

    @pytest.mark.parametrize("tool", ["Edit", "NotebookEdit"])
    def test_gates_every_write_tool(self, project, tmp_path, tool):
        """Gates every write tool."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        assert self.gate(project, transcript, tool=tool) == 2

    def test_a_missing_transcript_passes(self, project, tmp_path):
        """A missing transcript passes."""
        assert self.gate(project, tmp_path / "gone.jsonl") == 0

    def test_a_read_passes(self, project, tmp_path):
        """A read passes."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        assert self.gate(project, transcript, tool="Read") == 0

    def test_bad_input_passes(self, project):
        """Bad input passes."""
        assert (
            run(
                "guard_prose_style.py", "not json", project, hook_mode="enforce"
            ).returncode
            == 0
        )

    @pytest.mark.parametrize(
        ("parent", "child", "agent", "want"),
        [
            ([CHAT], [LOAD, LOADED], "a1", 0),
            ([LOAD, LOADED], [CHAT], "a1", 0),
            ([LOAD, LOADED], [CHAT], "a2", 0),
            ([CHAT], [CHAT], "a1", 2),
            ([CHAT], [LOAD, LOADED], "", 2),
        ],
    )
    def test_reads_the_files_of_the_agent_and_its_parent(
        self, project, tmp_path, parent, child, agent, want
    ):
        """A load by the calling agent or by its parent counts."""
        transcript = write_jsonl(tmp_path / "s.jsonl", *parent)
        write_jsonl(tmp_path / "s/subagents/agent-a1.jsonl", *child)
        assert self.gate(project, transcript, agent=agent) == want

    BLOCKED_COMMANDS: ClassVar = [
        'git commit -m "fix the thing"',
        "cd docs && git commit -m x",
        "git -C /workspaces/repo commit -m x",
        "/usr/bin/git commit -m x",
        "/usr/lib/git-core/git-commit -m x",
        "GIT_EDITOR=true git commit",
        "env -i git commit -m x",
        "sudo -u bob git commit -m x",
        "xargs git commit -m x",
        "if true; then git commit -m x; fi",
        "git \\\n  commit -m x",
        'bash -euo pipefail -c "git commit -m x"',
        'eval "git commit -m x"',
        'ssh host "git commit -m x"',
        "echo msg | git commit-tree HEAD^{tree} -p HEAD",
        "git notes --ref review add -m t",
        "git ci -m x",
        "git -c alias.x=commit x -m y",
        "x=`git commit -m wip`",
        'echo "$(gh pr create --fill)"',
        "gh pr create --title x --body y",
        "gh api graphql -F query=@m.graphql",
        "gh release create v1 notes-t x",
        "gs branch submit --fill",
        "gs ls",
        "git spice stack submit",
        "cat > docs/README.md <<'EOF'\nWe leverage it.\nEOF",
        "sed -i 's/a/b/' notes.md",
        "echo x | tee src/job.py",
        "python -c \"open('a.md', 'w').write('x')\"",
    ]

    @pytest.mark.parametrize("command", BLOCKED_COMMANDS)
    def test_blocks_a_command_that_names_a_tool(self, project, tmp_path, command):
        """Blocks a command that may write and names git, gh or a prose file."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        assert self.gate(project, transcript, tool="Bash", command=command) == 2

    @pytest.mark.parametrize(
        "command",
        [
            "uv run --active --no-sync pytest",
            "ls -la",
            "cat .gitignore",
            "echo the digits",
            "curl https://github.com/o/r",
            "rg logs/ -n",
            "pre-commit run --all-files",
            "cd ~/git/foo && ls",
            "gsutil cp gs://bucket/x .",
            "ls docs/gh-pages",
        ],
    )
    def test_passes_a_command_that_does_not(self, project, tmp_path, command):
        """Passes a command that names none of them."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        assert self.gate(project, transcript, tool="Bash", command=command) == 0

    @pytest.mark.parametrize(
        "command",
        [
            "cat brief.md",
            "sed -n '1,5p;/^## /p' a.py",
            "ls ~/git",
            'grep -rn "git commit" docs/',
            "git status",
            "git log --oneline -5 && git diff HEAD~1 -- a.py",
            "gh pr view 57; gh pr diff 57 | head",
            "gh issue view 57 --json body -q .body",
            "gh api repos/o/r/pulls/1/comments --paginate --jq '.[].body'",
            "cd docs && cat a.md",
            "git -C /w/r show HEAD:a.md | wc -l",
            "f=a.md\ncat $f | tail -5",
            'for f in *.md; do echo "== $f"; head -3 "$f"; done',
            "ls docs/*.md 2>/dev/null || echo none",
            "git branch --show-current 2>&1",
            "# look first\ngrep -c x a.md",
            "find . -name '*.py' | sort -u | uniq -c",
            "sed -n '/x/,+3p' a.md",
            "sed -n '1,5p; 10,12p' a.md",
            "sed -n '1,5p;' a.md",
            "sed -nE '/x/p' a.md",
            "git diff --ours a.md",
            "gh gist view 1 -f a.md",
            "gh project view 1 -q a.md",
            "gh ruleset view 1 -R o/a.md",
            "gh stack view",
            "gh -R o/r pr view 1",
            "gh --repo o/r issue view 1",
            "wc -l < a.md",
            'cat <"a.md" | head',
            "grep -c x < $f.md",
            'f=a.md\nwc -l < "$f"',
            'for f in *.md; do wc -l < "$f"; done',
            'wc -l < "$d"/a.md',
            'wc -l < docs/"a b".md',
            "wc -l < a\\ b.md",
            "gh --repo=o/r pr view 1",
            "gh -Ro/r pr view 1",
            "gh pr -R o/r view 1",
            "sed -n -e '1p' a.md",
            "sed -ne '1p' -e '3p' a.md",
            "gh api repos/{owner}/{repo}/pulls -q a.md",
            "git log HEAD..@{u} -- a.md",
            "rg -g '*.{md,py}' x",
            "grep \\{a,b\\} a.md",
            "for i in {1..3}; do cat a.md; done",
            "echo ${a},${b} a.md",
            "git diff HEAD@{1}..HEAD@{2} -- a.md",
            'gh api repos/{owner}/{repo}/pulls/"$n" -q a.md',
        ],
    )
    def test_passes_a_read(self, project, tmp_path, command):
        """Passes a command that only reads, though it names a tool or prose file."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        assert self.gate(project, transcript, tool="Bash", command=command) == 0

    @pytest.mark.parametrize("join", [" && ", "; ", " | ", "\n", " || ", " & "])
    def test_blocks_a_write_beside_a_read(self, project, tmp_path, join):
        """A write on either side of a join holds the whole command."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        for parts in (["cat a.md", "git commit -m x"], ["git commit -m x", "ls"]):
            command = join.join(parts)
            assert self.gate(project, transcript, tool="Bash", command=command) == 2

    @pytest.mark.parametrize(
        "command",
        [
            "cat a.md > b.md",
            "echo x >> a.md",
            "cat a.md >& out",
            "for f in a.md; do cat $f; done > out",
            "cat <<EOF\nx\nEOF\ngit log",
            'echo "$(git commit -m x)"',
            "cat <(git commit -m x) a.md",
            "cat a#b.md; git commit -m x",
            "git log # it's\ngit commit -m 'x'",
            "sed -n 'w b.md' a.md",
            "sed -n 's/a/b/w c' a.md",
            "sed -n 1p a.md -i",
            "git diff --output=a.md",
            "git log --outp a.md",
            "git -c core.pager=x log",
            "git grep -nOvim x",
            "git branch new-one",
            "GIT_EXTERNAL_DIFF=x git diff",
            "sort -uo b.md a.md",
            "uniq a.md b.md",
            "find . -name a.md -fprint b",
            "find . -name a.md -exec rm {} +",
            "rg --pre x y a.md",
            "gh api repos/o/r/issues -f title=x",
            "gh api repos/o/r/issues -XPOST",
            "gh pr comment 1 -b x",
            "gh issue create --title x --body y",
            "gh issue comment 1 -b x",
            "make docs.md",
            "cat 'a.md",
            "git",
            "gh pr",
            "sed -n a.md",
            "cat a.md >",
            "sed -n '1,+3w b' a.md",
            "sed -n '1p;w b' a.md",
            "sed -ni '1p' a.md",
            "git diff --outp=a.md",
            "gh -R o/r pr create --fill",
            "gh stack submit",
            "cat <<EOF\ngit\nEOF",
            "cat <<< a.md",
            "cat <(git commit -m x)",
            "cat <> a.md",
            'wc -l < "$(rm a.md)"',
            'wc -l < a"$(rm b.md)"',
            '< "$f" rm a.md',
            "sed -n -e 1p -e 'w b.md' a.md",
            "sed -n 1p -e 'w b.md' a.md",
            "sed -n -e 'w b.md' a.md",
            "gh --repo=o/r pr create --fill",
            "gh -Ro/r pr create --fill",
            "gh pr -R view create --fill",
            "gh -R o/r api -X POST repos/o/r/issues",
            "< ls git commit -m x",
            "<''ls git commit -m x",
            "cat < a.md > b.md",
            "sort \\-o b.md a.md",
            "sort -\\o b.md a.md",
            "sed -n 1p e.md \\-i",
            "git diff \\--output=a.md",
            "sort {-o,b.md} a.md",
            'sort {"-o",b.md} a.md',
            "sort {{x},-o} a.md",
            "sort -{n..o} b.md a.md",
            "sort {-..-}o b.md a.md",
            "sort -{\\o..o} b.md a.md",
            "sort -{'n'..'o'} b.md a.md",
            "sort -{0..o} b.md a.md",
            "sort -{-..0} b.md a.md",
            "sort -{n'..'o} b.md a.md",
            'sort -{n".."o} b.md a.md',
            "sort -{n.\\.o} b.md a.md",
            "sort -{n.'.'o} b.md a.md",
            "git diff --no-index -{-'..'-}output=b.md a.md e.md",
            "find d.md -{d'..'d}elete",
            "sort -{n.$q.o} b.md a.md",
            "sort -{n.${q}.o} b.md a.md",
            'sort -{n."$q".o} b.md a.md',
            "sort -{n.''.o} b.md a.md",
            "A\\=x/run.py",
        ],
    )
    def test_blocks_what_may_write(self, project, tmp_path, command):
        """Holds a writing flag, and any command not known to read."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        assert self.gate(project, transcript, tool="Bash", command=command) == 2

    @pytest.mark.parametrize("mode", ["off", "advise"])
    def test_passes_below_enforce(self, project, tmp_path, mode):
        """Passes below enforce."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        assert self.gate(project, transcript, hook_mode=mode) == 0

    def test_passes_by_default(self, project, tmp_path):
        """Passes by default."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        assert self.gate(project, transcript, hook_mode="") == 0

    def test_the_project_file_wins(self, project, tmp_path):
        """The project file wins."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        set_project(project, hook_mode="off")
        assert self.gate(project, transcript, hook_mode="enforce") == 0
        set_project(project, hook_mode="enforce")
        assert self.gate(project, transcript, hook_mode="off") == 2

    def test_a_project_file_with_a_byte_order_mark_still_enforces(
        self, project, tmp_path
    ):
        """A byte-order mark from a Windows editor keeps the file's mode."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        (project / ".claude").mkdir(exist_ok=True)
        (project / ".claude/say-less.json").write_text(
            '﻿{"hook_mode": "enforce"}', encoding="utf-8"
        )
        assert self.gate(project, transcript, hook_mode="advise") == 2

    @pytest.mark.parametrize("project_mode", [None, "enforced"])
    def test_a_bad_project_mode_keeps_the_user_mode(
        self, project, tmp_path, project_mode
    ):
        """A project mode that is not a mode leaves the user setting in place."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        set_project(project, hook_mode=project_mode)
        assert self.gate(project, transcript, hook_mode="enforce") == 2

    def test_skips_an_excluded_file(self, project, tmp_path):
        """Skips an excluded file."""
        transcript = write_jsonl(tmp_path / "t.jsonl", CHAT)
        assert self.gate(project, transcript, exclude='["*.md"]') == 0
        assert self.gate(project, transcript, exclude="docs/*, *.md") == 0
        assert self.gate(project, transcript, exclude="*.py") == 2


class TestReply:
    """The dash check on a reply under `enforce`."""

    @staticmethod
    def decision(project, reply, *, active=False, hook_mode="enforce"):
        """Run the reply check on one reply.

        Returns:
            `block` or `pass`.

        """
        payload = {"stop_hook_active": active, "last_assistant_message": reply}
        out = run("guard_reply_prose.py", payload, project, hook_mode=hook_mode).stdout
        return json.loads(out)["decision"] if out.strip() else "pass"

    @pytest.mark.parametrize(
        ("reply", "want"),
        [
            ("The job writes the report to the Volume.", "pass"),
            ("", "pass"),
            ("The pre-commit run passes.", "pass"),
            ("The run passes — and the report lands.", "block"),
            ("The run passes \u2013 and the report lands.", "block"),
            ("It takes 2\u20133 runs.", "block"),
            ("The log reads:\n```\nrun \u2014 done\n```\nIt passed.", "pass"),
            ("The flag is `a \u2014 b`.", "pass"),
            ("Run ``a \u2014 b`` now.", "pass"),
            ("Run this:\n\n    a \u2014 b\n\nDone.", "pass"),
            ("The log reads:\n~~~\nrun \u2014 done\n~~~\nIt passed.", "pass"),
            ("A fence:\n````\n```\nrun \u2014 done\n```\n````\nIt passed.", "pass"),
            ("A fence:\n````\n```\nrun\n```\n````\nIt passed \u2014 twice.", "block"),
            ("An open fence:\n```\nrun \u2014 done\n", "pass"),
            ("Wrap it in ``` then run it \u2014 done.", "block"),
            ("word " * 120, "pass"),
        ],
    )
    def test_checks_the_reply(self, project, reply, want):
        """Checks the reply."""
        assert self.decision(project, reply) == want

    @pytest.mark.parametrize(
        ("reply", "want"),
        [
            ("#12 is ready.", "block"),
            ("See PR 34.", "block"),
            ("See pull request 34.", "block"),
            ("Work item #12 is ready.", "block"),
            ("#12 and #13 pass.", "block"),
            ("#12, #13 and `x`.", "block"),
            ("#12 is ready. #12, the retry fix.", "block"),
            ("#12, the retry fix, is ready. Merge #12.", "pass"),
            ("`#2117`, every rule a row fails. Then #2117.", "pass"),
            ("#2117, every rule a row fails.", "pass"),
            ("PR 34: retry the load.", "pass"),
            ('PR #34 "Retry the load" is open.', "pass"),
            ("The retry fix (work item #12) is ready.", "pass"),
            ("[#12](https://x.test/12), the retry fix.", "pass"),
            ("| #12 | retry the load |", "pass"),
            ("Run `gh pr view 34` on `#12`.", "pass"),
            ("```\n#12\nPR 34\n```", "pass"),
            ("It is written in C#12.", "pass"),
            ("See https://x.test/page#12 and [the part](#12).", "pass"),
            ("That is the #1 cause.", "pass"),
        ],
    )
    def test_checks_each_number(self, project, reply, want):
        """A number needs a title at its first use."""
        assert self.decision(project, reply) == want

    def test_names_the_number(self, project):
        """The reason names the number."""
        payload = {"last_assistant_message": "Merge PR 34."}
        out = run("guard_reply_prose.py", payload, project, hook_mode="enforce").stdout
        assert "PR 34 has no title" in json.loads(out)["reason"]

    def test_never_flags_a_number_in_code(self, monkeypatch):
        """No number in a code span or block is flagged."""
        monkeypatch.syspath_prepend(str(HOOKS))
        import guard_reply_prose
        import prose_settings

        checker = prose_settings.load_checker()
        random = Random(65)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
        words = ["the", "run", "is", "done", ".", ",", "(", ")", "-", "see", "é"]
        spans = ["`{}`", "``a ` {}``", "`see\n{}`"]
        blocks = ["```\n{}\n```", "~~~\n{}\n~~~", "    {}", "```\n{}"]
        for _ in range(500):
            lines = []
            for _ in range(random.randint(1, 4)):
                number = random.choice(["#{}", "PR {}", "pull request {}"]).format(
                    random.randint(2, 999)
                )
                prose = " ".join(random.choices(words, k=random.randint(1, 5)))
                span = random.choice(spans).format(number)
                lines.append(f"{prose} {span} {prose}")
            # An open fence runs to the end, so the block goes last.
            lines += ["", random.choice(blocks).format(number)]
            reply = random.choice(["\n", "\r\n"]).join(lines)
            assert guard_reply_prose.bare_numbers(checker, reply) == [], repr(reply)

    def test_blocks_once_a_turn(self, project):
        """Blocks once a turn."""
        assert self.decision(project, "A reply — here.", active=True) == "pass"

    def test_passes_below_enforce(self, project):
        """Passes below enforce."""
        assert self.decision(project, "A reply — here.", hook_mode="advise") == "pass"


class TestAfterWrite:
    """The report after a write under `advise` and `enforce`."""

    @staticmethod
    def report(project, path, **options):
        """Run the report on one file.

        Returns:
            The report, or empty where the hook stays quiet.

        """
        payload = {"tool_input": {"file_path": str(path)}}
        out = run("prose_after_write.py", payload, project, **options).stdout
        if not out.strip():
            return ""
        return json.loads(out)["hookSpecificOutput"]["additionalContext"]

    @pytest.fixture
    def dash(self, project):
        """Write a Markdown file holding an em dash.

        Returns:
            The path written.

        """
        path = project / "docs/dash.md"
        path.parent.mkdir()
        path.write_text("The report holds the account figures — here.\n")
        return path

    def test_reports_by_default(self, project, dash):
        """Reports by default."""
        assert "Em dash" in self.report(project, dash)

    def test_is_quiet_on_a_clean_file(self, project):
        """Is quiet on a clean file."""
        (project / "clean.md").write_text("The job writes one row.\n")
        assert not self.report(project, project / "clean.md")

    def test_is_quiet_on_a_file_that_is_not_prose(self, project):
        """Is quiet on a file that is not prose."""
        (project / "notes.txt").write_text("nothing — to see\n")
        assert not self.report(project, project / "notes.txt")

    def test_is_quiet_on_a_missing_file(self, project):
        """Is quiet on a missing file."""
        assert not self.report(project, project / "missing.md")

    def test_is_quiet_when_off(self, project, dash):
        """Is quiet when off."""
        assert not self.report(project, dash, hook_mode="off")
        set_project(project, hook_mode="off")
        assert not self.report(project, dash, hook_mode="enforce")

    def test_skips_an_excluded_file(self, project, dash):
        """Skips an excluded file."""
        set_project(project, exclude=["docs/*"])
        assert not self.report(project, dash)

    def test_reports_python_strings(self, project):
        """Reports python strings."""
        (project / "a.py").write_text('"""Load the rows — all of them."""\n')
        assert "Em dash" in self.report(project, project / "a.py")

    @pytest.mark.skipif(shutil.which("uvx") is None, reason="needs uvx")
    def test_runs_vale_when_on(self, project, dash, tmp_path, monkeypatch):
        """Runs vale when on."""
        # The hook runs the `vale` a user installed. The test stands one in.
        shim = tmp_path / "bin" / "vale"
        shim.parent.mkdir()
        # The real home holds the `uv` cache.
        shim.write_text(
            f"#!/bin/sh\nHOME='{Path.home()}' exec uvx --quiet --from vale==3.31.0 vale \"$@\"\n"
        )
        shim.chmod(0o755)
        monkeypatch.setenv("PATH", f"{shim.parent}{os.pathsep}{os.environ['PATH']}")
        dash.write_text("We hold the account figures \u2014 here.\n")
        report = self.report(project, dash, vale="true")
        assert "Google.We" in report
        assert "SayLess.EmDash" not in report
        assert "is installed, and the styles" not in report
        assert "docs/dash.md" in report
        assert "/docs/dash.md" not in report

    def test_warns_about_another_vale_release(
        self, project, dash, tmp_path, monkeypatch
    ):
        """Warns about another vale release."""
        fake = tmp_path / "bin" / "vale"
        fake.parent.mkdir()
        fake.write_text(
            '#!/bin/sh\n[ "$1" = --version ] && echo "vale version 3.9.1"\nexit 0\n'
        )
        fake.chmod(0o755)
        monkeypatch.setenv("PATH", f"{fake.parent}{os.pathsep}{os.environ['PATH']}")
        report = self.report(project, dash, vale="true")
        assert "Vale 3.9.1 is installed" in report
        assert "uv tool install vale==3.31.0" in report

    def test_runs_the_checker_beside_vale(self, project, tmp_path, monkeypatch):
        """Vale adds to the checker and never stands in for it."""
        fake = tmp_path / "bin" / "vale"
        fake.parent.mkdir()
        fake.write_text("#!/bin/sh\necho 'page.md:1:1:Google.We:We.'\nexit 1\n")
        fake.chmod(0o755)
        monkeypatch.setenv("PATH", f"{fake.parent}{os.pathsep}{os.environ['PATH']}")
        (project / "page.md").write_text("The job modified the rows.\n")
        report = self.report(project, project / "page.md", vale="true")
        assert "Google.We" in report
        assert "Long word: modify" in report

    def test_a_fault_in_the_checker_keeps_the_vale_report(self, monkeypatch):
        """A fault in the checker thread leaves the report from Vale beside it."""
        monkeypatch.syspath_prepend(str(HOOKS))
        import prose_after_write

        def deep(*_):
            raise RecursionError

        broken = SimpleNamespace(load_patterns=lambda: [], check_file=deep)
        assert prose_after_write.checker(broken, Path("a.py"), Path()) == ""

    def test_leaves_a_reference_to_both_checks(self, project, tmp_path, monkeypatch):
        """A reference lists the banned strings, so neither check reads it."""
        fake = tmp_path / "bin" / "vale"
        fake.parent.mkdir()
        fake.write_text(
            "#!/bin/sh\necho 'x.md:1:1:SayLess.BannedPhrases:just.'\nexit 1\n"
        )
        fake.chmod(0o755)
        monkeypatch.setenv("PATH", f"{fake.parent}{os.pathsep}{os.environ['PATH']}")
        reference = project / "skills/prose/references/banned-phrases.md"
        reference.parent.mkdir(parents=True)
        reference.write_text("- just\n")
        assert not self.report(project, reference, vale="true")

    def test_runs_the_checker_alone_on_python(self, project, tmp_path, monkeypatch):
        """Vale reads Markdown alone, so a Python file gets the checker."""
        fake = tmp_path / "bin" / "vale"
        fake.parent.mkdir()
        fake.write_text("#!/bin/sh\necho 'a.py:1:1:Google.We:We.'\nexit 1\n")
        fake.chmod(0o755)
        monkeypatch.setenv("PATH", f"{fake.parent}{os.pathsep}{os.environ['PATH']}")
        (project / "a.py").write_text('"""Load the rows — all of them."""\n')
        report = self.report(project, project / "a.py", vale="true")
        assert "Google.We" not in report
        assert "Em dash" in report

    def test_says_when_vale_fails(self, project, dash, tmp_path, monkeypatch):
        """A Vale error is reported beside the checker's findings."""
        fake = tmp_path / "bin" / "vale"
        fake.parent.mkdir()
        fake.write_text("#!/bin/sh\necho 'E100 [--config] Runtime error' >&2\nexit 2\n")
        fake.chmod(0o755)
        monkeypatch.setenv("PATH", f"{fake.parent}{os.pathsep}{os.environ['PATH']}")
        report = self.report(project, dash, vale="true")
        assert "Vale failed: E100 [--config] Runtime error" in report
        assert "Em dash" in report

    def test_says_when_vale_cannot_run(self, project, dash, monkeypatch):
        """Says when vale cannot run."""
        monkeypatch.setenv("PATH", "")
        report = self.report(project, dash, vale="true")
        assert "Vale is not installed" in report
        assert "uv tool install vale==3.31.0" in report


class TestScratch:
    """Scratch files and tool state, which get no report after a write."""

    TEXT: ClassVar = {
        ".md": "The rows load — all of them.\n",
        ".py": '"""Load the rows — all of them."""\n',
    }

    @classmethod
    def page(cls, path):
        """Write a file holding a fault.

        Returns:
            The path written.

        """
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(cls.TEXT[path.suffix])
        return path

    @pytest.fixture
    def home(self, tmp_path):
        """Name the home folder `run` hands the hook.

        Returns:
            The folder.

        """
        return tmp_path / "home"

    @pytest.mark.parametrize("folder", [".cache", ".local/state"])
    @pytest.mark.parametrize("name", ["a.md", "a.py"])
    def test_is_quiet_in_a_skipped_folder(self, project, home, folder, name):
        """A file in either folder gets no report."""
        page = self.page(home / folder / "s" / name)
        assert not TestAfterWrite.report(project, page)

    @pytest.mark.parametrize("folder", [".cache", ".local/state"])
    @pytest.mark.parametrize("name", ["pr.md", "pr-63.md"])
    def test_reports_the_text_of_a_pull_request(self, project, home, folder, name):
        """The two names still get a report."""
        page = self.page(home / folder / name)
        assert "Em dash" in TestAfterWrite.report(project, page)

    @pytest.mark.parametrize("folder", [".cache", ".local/state"])
    @pytest.mark.parametrize("name", ["a.md", "a.py"])
    @pytest.mark.parametrize("git", ["folder", "file"])
    def test_reports_in_a_checkout(self, project, home, folder, name, git):
        """A clone or a worktree in a skipped folder gets its report."""
        repo = home / folder / "repo"
        page = self.page(repo / "docs" / name)
        if git == "folder":
            (repo / ".git").mkdir()
        else:
            (repo / ".git").write_text("gitdir: /elsewhere\n")
        assert "Em dash" in TestAfterWrite.report(project, page)

    def test_a_checkout_at_home_changes_nothing(self, project, home):
        """The search for `.git` stops at the skipped folder."""
        page = self.page(home / ".cache/a.md")
        (home / ".git").mkdir()
        assert not TestAfterWrite.report(project, page)

    def test_exclude_still_applies_in_a_checkout(self, project, home):
        """The `exclude` setting adds to the rule."""
        page = self.page(home / ".cache/repo/pr.md")
        (page.parent / ".git").mkdir()
        assert not TestAfterWrite.report(project, page, exclude="*pr.md")

    @pytest.mark.parametrize("name", ["a.md", "pr.md"])
    def test_follows_a_link_into_a_skipped_folder(self, project, home, name):
        """The place and the name of the real file count."""
        link = project / name
        link.symlink_to(self.page(home / ".cache/a.md"))
        assert not TestAfterWrite.report(project, link)

    def test_follows_a_link_out_of_a_skipped_folder(self, project, home):
        """A link to a file outside gets a report."""
        link = home / ".cache/a.md"
        link.parent.mkdir(parents=True)
        link.symlink_to(self.page(project / "a.md"))
        assert "Em dash" in TestAfterWrite.report(project, link)

    def test_follows_a_skipped_folder_that_is_a_link(self, project, home, tmp_path):
        """A `~/.cache` that points elsewhere is skipped there."""
        page = self.page(tmp_path / "disk/a.md")
        home.mkdir()
        (home / ".cache").symlink_to(page.parent)
        assert not TestAfterWrite.report(project, page)

    def test_the_checker_by_hand_still_reads_it(self, home):
        """`check_prose.py` takes no notice of the rule."""
        page = self.page(home / ".cache/a.md")
        done = subprocess.run(
            [sys.executable, str(HOOKS.parent / "skills/prose/scripts/check_prose.py"), str(page)],
            capture_output=True,
            text=True,
            env={**os.environ, "HOME": str(home)},
            check=False,
        )
        assert "Em dash" in done.stdout

    def test_enforce_still_blocks_a_first_write(self, project, home, tmp_path):
        """The guard holds a write under `~/.cache` until the skill loads."""
        payload = {
            "transcript_path": str(write_jsonl(tmp_path / "t.jsonl", CHAT)),
            "tool_name": "Write",
            "tool_input": {"file_path": str(home / ".cache/a.md")},
        }
        done = run("guard_prose_style.py", payload, project, hook_mode="enforce")
        assert done.returncode == 2

    def test_never_silences_a_checkout(self, tmp_path, monkeypatch):
        """No file in a checkout is skipped, at any depth, name or folder."""
        monkeypatch.syspath_prepend(str(HOOKS))
        import prose_settings

        random = Random(63)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
        for case in range(300):
            home = tmp_path / str(case)
            monkeypatch.setenv("HOME", str(home))
            folder = home / random.choice([".cache", ".local/state"])
            parts = random.choices(["a", "b c", ".d", "pr"], k=random.randint(0, 4))
            name = random.choice(["a", "pr", "pr-1", "README", ".x"])
            page = self.page(folder.joinpath(*parts, name + random.choice([".md", ".py"])))
            # Any folder from the skipped one down to the file can hold `.git`.
            repo = folder.joinpath(*parts[: random.randint(0, len(parts))])
            if random.random() < 0.5:
                (repo / ".git").mkdir()
            else:
                (repo / ".git").touch()
            if random.random() < 0.3:
                link = home / "links" / page.name
                link.parent.mkdir()
                link.symlink_to(page)
                page = link
            assert not prose_settings.scratch(page), page


class TestTerms:
    """The repo list of terms the checks leave alone, with real Vale."""

    PAGE = "The steps live in a TOML file.\n"

    @staticmethod
    def report(project, text, terms=None, lines=None):
        """Write a page, set the `terms` key and report on the page.

        Returns:
            The report, or empty where the hook stays quiet.

        """
        page = project / "page.md"
        page.write_text(text)
        if terms is not None:
            set_project(project, terms=terms)
        if lines is not None:
            (project / terms).write_text(lines)
        payload = {"tool_input": {"file_path": str(page)}}
        out = run("prose_after_write.py", payload, project, vale="true").stdout
        return (
            json.loads(out)["hookSpecificOutput"]["additionalContext"]
            if out.strip()
            else ""
        )

    def test_reports_the_term_without_a_list(self, project):
        """A repo with no `terms` key gets the report as before."""
        assert "Google.Acronyms" in self.report(project, self.PAGE)

    def test_leaves_a_listed_term_alone(self, project):
        """A listed word passes Vale."""
        report = self.report(project, self.PAGE, "terms.txt", "TOML\n\n")
        assert "Google.Acronyms" not in report
        assert "did not load" not in report

    def test_reads_each_line_as_a_literal(self, project):
        """A line holding `C++` leaves Vale running, and a phrase clears too."""
        report = self.report(project, self.PAGE, "terms.txt", "C++\nrelease train\n")
        assert "Vale failed" not in report
        assert "Google.Acronyms" in report

    def test_drops_a_missing_file_and_says_so(self, project):
        """A missing terms file leaves Vale running without the list."""
        report = self.report(project, self.PAGE, "terms.txt")
        assert "terms file `terms.txt` did not load" in report
        assert "Google.Acronyms" in report

    def test_the_checker_skips_a_listed_term(self, project):
        """A listed word drops from the checker report as well."""
        text = "The team will leverage it.\n"
        assert "Long word: leverage" in self.report(project, text)
        listed = self.report(project, text, "terms.txt", "leverage\n")
        assert "Long word: leverage" not in listed


# The gate runs on these tools alone in the tests that empty `PATH`.
GATE_TOOLS = ("sh", "grep", "sed", "head", "tr", "cat", "dirname", "wc", "mktemp", "rm")


class TestGate:
    """The sh gate in front of each hook, which starts no `uv` it can skip."""

    @staticmethod
    def gate(project, tmp_path, event, payload, *, project_dir=True, **options):
        """Run the `hooks.json` command for one event with a `uv` that records its start.

        Returns:
            Whether the gate started `uv`, and the finished process.

        """
        bin_dir = tmp_path / "bin"
        bin_dir.mkdir(exist_ok=True)
        marker = tmp_path / "started"
        marker.unlink(missing_ok=True)
        (bin_dir / "uv").write_text(
            f"#!/bin/sh\ncat >/dev/null\ntouch {marker}\necho out\necho err >&2\nexit 2\n"
        )
        (bin_dir / "uv").chmod(0o755)
        hooks = json.loads((HOOKS / "hooks.json").read_text())["hooks"]
        command = hooks[event][0]["hooks"][0]["command"]
        env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_")}
        env.update(
            PATH=f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            CLAUDE_PROJECT_DIR=str(project) if project_dir else "",
            CLAUDE_PLUGIN_ROOT=str(HOOKS.parent),
        )
        env.update({f"CLAUDE_PLUGIN_OPTION_{k.upper()}": v for k, v in options.items()})
        done = subprocess.run(
            [shutil.which("sh"), "-c", command],
            input=payload if isinstance(payload, str) else json.dumps(payload),
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        return marker.exists(), done

    WRITE_MD: ClassVar = {"tool_name": "Write", "tool_input": {"file_path": "/p/a.md"}}

    @pytest.mark.parametrize(
        ("event", "payload", "hook_mode", "want"),
        [
            ("PostToolUse", {"tool_input": {"file_path": "/p/a.md"}}, "", True),
            ("PostToolUse", {"tool_input": {"file_path": "/p/a.py"}}, "advise", True),
            ("PostToolUse", {"tool_input": {"file_path": "/p/a.md"}}, "off", False),
            ("PostToolUse", {"tool_input": {"file_path": "/p/a.md"}}, " OFF ", False),
            ("PostToolUse", {"tool_input": {"file_path": "/p/a.json"}}, "", False),
            ("PreToolUse", WRITE_MD, "enforce", True),
            ("PreToolUse", WRITE_MD, "advise", False),
            ("PreToolUse", WRITE_MD, "enforce\n", True),
            ("PreToolUse", WRITE_MD, "enforce\r", True),
            # The guard alone decides which commands it blocks.
            (
                "PreToolUse",
                {"tool_name": "Bash", "tool_input": {"command": "ls"}},
                "enforce",
                True,
            ),
            (
                "PreToolUse",
                {"tool_name": "Bash", "tool_input": {"command": "git log"}},
                "advise",
                False,
            ),
            ("Stop", {"last_assistant_message": "A reply."}, "enforce", False),
            (
                "Stop",
                {"last_assistant_message": "A reply \u2014 here."},
                "enforce",
                True,
            ),
            (
                "Stop",
                '{"last_assistant_message": "A reply \\u2013 here."}',
                "enforce",
                True,
            ),
            (
                "Stop",
                {"last_assistant_message": "A reply \u2014 here."},
                "advise",
                False,
            ),
            ("Stop", {"last_assistant_message": "See #12."}, "enforce", True),
            ("Stop", {"last_assistant_message": "See PR\t34."}, "enforce", True),
            ("Stop", {"last_assistant_message": "Pull Request 34."}, "enforce", True),
            ("Stop", {"last_assistant_message": "See #12."}, "advise", False),
        ],
    )
    def test_starts_uv_only_where_the_hook_has_work(
        self, project, tmp_path, event, payload, hook_mode, want
    ):
        """Starts uv only where the hook has work."""
        started, _ = self.gate(project, tmp_path, event, payload, hook_mode=hook_mode)
        assert started == want

    @pytest.mark.parametrize(
        ("project_mode", "hook_mode", "want"),
        [
            ("advise", "enforce", False),
            (" Off ", "enforce", False),
            ("enforce", "off", True),
            ("bogus", "enforce", True),
            ("bogus", "off", False),
            (None, "off", True),
        ],
    )
    def test_the_project_file_wins(
        self, project, tmp_path, project_mode, hook_mode, want
    ):
        """The gate reads a plain mode from the project file, and starts the hook on any other value."""
        set_project(project, hook_mode=project_mode)
        started, _ = self.gate(
            project, tmp_path, "PreToolUse", self.WRITE_MD, hook_mode=hook_mode
        )
        assert started == want

    @pytest.mark.parametrize(
        "command", [*TestGuard.BLOCKED_COMMANDS, "cd x\x1bgit status"]
    )
    def test_starts_uv_on_every_command_the_guard_blocks(
        self, project, tmp_path, command
    ):
        """The gate never skips a command the Python would block."""
        payload = {"tool_name": "Bash", "tool_input": {"command": command}}
        started, _ = self.gate(
            project, tmp_path, "PreToolUse", payload, hook_mode="enforce"
        )
        assert started

    def test_starts_on_a_key_it_cannot_read_for_sure(self, project, tmp_path):
        """A file naming the key twice is left to the Python, which parses it."""
        (project / ".claude").mkdir()
        (project / ".claude/say-less.json").write_text(
            '{"x": {"hook_mode": "off"}, "hook_mode": "enforce"}'
        )
        started, _ = self.gate(
            project, tmp_path, "PreToolUse", self.WRITE_MD, hook_mode="off"
        )
        assert started

    def test_every_script_it_runs_has_a_lock(self):
        """The gate runs each script with `--locked`, which fails without a lock."""
        scripts = re.findall(r"script=(\S+)", (HOOKS / "gate.sh").read_text())
        assert scripts
        assert all((HOOKS / f"{name}.lock").is_file() for name in scripts)

    def test_starts_without_a_project_dir(self, project, tmp_path):
        """Without a project dir the gate cannot read the mode, so the hook starts."""
        started, _ = self.gate(
            project, tmp_path, "PreToolUse", self.WRITE_MD, project_dir=False
        )
        assert started

    @pytest.mark.parametrize(
        ("uv", "hook_mode", "want"),
        [
            (None, "advise", "uv is not on PATH"),
            ("exit 0", "advise", None),
            ("exit 2", "advise", "no Python 3.12"),
            (None, "off", None),
        ],
    )
    def test_warns_at_the_start_where_uv_is_missing(
        self, project, tmp_path, uv, hook_mode, want
    ):
        """Warns the user and Claude once, where a hook would need uv or Python."""
        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        for tool in GATE_TOOLS:
            (bin_dir / tool).symlink_to(shutil.which(tool))
        if uv:
            (bin_dir / "uv").write_text(f"#!/bin/sh\n{uv}\n")
            (bin_dir / "uv").chmod(0o755)
        hooks = json.loads((HOOKS / "hooks.json").read_text())["hooks"]
        assert hooks["SessionStart"][0]["matcher"] == "startup"
        env = {
            "PATH": str(bin_dir),
            "CLAUDE_PROJECT_DIR": str(project),
            "CLAUDE_PLUGIN_ROOT": str(HOOKS.parent),
            "CLAUDE_PLUGIN_OPTION_HOOK_MODE": hook_mode,
        }
        done = subprocess.run(
            [
                str(bin_dir / "sh"),
                "-c",
                hooks["SessionStart"][0]["hooks"][0]["command"],
            ],
            input="{}",
            capture_output=True,
            text=True,
            env=env,
            check=True,
        )
        if not want:
            assert not done.stdout.strip()
            return
        out = json.loads(done.stdout)
        assert want in out["systemMessage"]
        assert want in out["hookSpecificOutput"]["additionalContext"]

    def test_passes_the_block_of_the_guard_through(self, project, tmp_path):
        """A block the guard marks keeps its exit code and both streams."""
        done = self.run_with_uv(
            project,
            tmp_path,
            "PreToolUse",
            self.WRITE_MD,
            'echo out; echo err >&2; echo block > "$SAY_LESS_BLOCKED"; exit 2',
        )
        assert (done.returncode, done.stdout, done.stderr) == (2, "out\n", "err\n")

    @pytest.mark.parametrize(
        ("event", "payload"),
        [
            ("PreToolUse", WRITE_MD),
            ("PostToolUse", {"tool_input": {"file_path": "/p/a.md"}}),
            ("Stop", {"last_assistant_message": "A reply \u2014 here."}),
        ],
    )
    def test_never_blocks_where_uv_fails(self, project, tmp_path, event, payload):
        """An exit 2 with no mark from the guard comes from uv, so the call goes ahead."""
        done = self.run_with_uv(
            project, tmp_path, event, payload, "echo uv broke >&2; exit 2"
        )
        assert done.returncode == 1
        assert "uv broke" in done.stderr
        assert f"sh '{HOOKS.resolve()}/setup.sh'" in done.stderr

    def test_ignores_a_mark_outside_the_guard(self, project, tmp_path):
        """Only the guard blocks by exit code, so a mark on another event counts for nothing."""
        done = self.run_with_uv(
            project,
            tmp_path,
            "Stop",
            {"last_assistant_message": "A reply \u2014 here."},
            'echo block > "$SAY_LESS_BLOCKED"; exit 2',
        )
        assert done.returncode == 1

    @staticmethod
    def run_with_uv(project, tmp_path, event, payload, uv, **options):
        """Run the `hooks.json` command for one event with a `uv` from the test.

        Returns:
            The finished process.

        """
        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        for tool in GATE_TOOLS:
            (bin_dir / tool).symlink_to(shutil.which(tool))
        (bin_dir / "uv").write_text(f"#!/bin/sh\ncat >/dev/null\n{uv}\n")
        (bin_dir / "uv").chmod(0o755)
        hooks = json.loads((HOOKS / "hooks.json").read_text())["hooks"]
        return subprocess.run(
            [str(bin_dir / "sh"), "-c", hooks[event][0]["hooks"][0]["command"]],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            env={
                "PATH": str(bin_dir),
                "CLAUDE_PROJECT_DIR": str(project),
                "CLAUDE_PLUGIN_ROOT": str(HOOKS.parent),
                "CLAUDE_PLUGIN_OPTION_HOOK_MODE": "enforce",
                **options,
            },
            check=False,
        )

    def test_runs_each_hook_offline(self):
        """Runs each hook with `--offline`, so a hook never downloads."""
        runs = re.findall(r"uv run [^\n]*", (HOOKS / "gate.sh").read_text())
        assert runs
        assert all("--offline" in run and "--locked" in run for run in runs)

    def test_names_the_setup_where_uv_fails(self, project, tmp_path):
        """A `uv` that cannot start the hook lets the call go ahead and names setup."""
        done = self.run_with_uv(
            project, tmp_path, "PreToolUse", self.WRITE_MD, "echo nope >&2; exit 1"
        )
        assert done.returncode == 1
        assert "nope" in done.stderr
        assert f"sh '{HOOKS.resolve()}/setup.sh'" in done.stderr

    def test_warns_at_the_start_where_the_packages_are_missing(self, project, tmp_path):
        """Names the setup command once, where the offline sync finds no packages."""
        done = self.run_with_uv(
            project,
            tmp_path,
            "SessionStart",
            {},
            'case "$1" in sync) exit 1 ;; esac\nexit 0',
        )
        out = json.loads(done.stdout)
        assert "setup.sh" in out["systemMessage"]
        assert "setup.sh" in out["hookSpecificOutput"]["additionalContext"]

    def test_names_the_fix_above_the_error(self, project, tmp_path):
        """Claude Code shows the first line alone, so that line names the set-up."""
        done = self.run_with_uv(
            project, tmp_path, "PostToolUse", self.WRITE_MD, "echo nope >&2; exit 1"
        )
        first, *rest = done.stderr.splitlines()
        assert "/say-less:set-up" in first
        assert "nope" in rest

    @pytest.mark.parametrize(("option", "warns"), [("true", True), ("false", False)])
    def test_warns_at_the_start_where_vale_is_on_and_missing(
        self, project, tmp_path, option, warns
    ):
        """The `vale` option without Vale warns once, as missing packages do."""
        done = self.run_with_uv(
            project,
            tmp_path,
            "SessionStart",
            {},
            "exit 0",
            CLAUDE_PLUGIN_OPTION_VALE=option,
        )
        assert ("--vale" in done.stdout) is warns

    def test_the_vale_setting_of_a_repo_warns_too(self, project, tmp_path):
        """A repo that turns Vale on warns a teammate who has none."""
        (project / ".claude").mkdir(exist_ok=True)
        (project / ".claude/say-less.json").write_text('{"vale": true}')
        done = self.run_with_uv(project, tmp_path, "SessionStart", {}, "exit 0")
        assert "--vale" in done.stdout

    def test_init_runs_the_setup(self):
        """`claude --init-only` gets a container ready with no prompt."""
        hooks = json.loads((HOOKS / "hooks.json").read_text())["hooks"]
        assert hooks["Setup"][0]["matcher"] == "init"
        assert hooks["Setup"][0]["hooks"][0]["command"].endswith(
            '/hooks/setup.sh" --tools'
        )

    @pytest.mark.parametrize(
        ("args", "code"), [((), 1), (("--tools",), 0), (("--check", "--tools"), 1)]
    )
    def test_setup_installs_uv_where_asked(self, tmp_path, args, code):
        """Only `--tools` without `--check` fetches `uv`, and the same run then uses it."""
        bin_dir, home = tmp_path / "bin", tmp_path / "home"
        bin_dir.mkdir()
        for tool in (*GATE_TOOLS, "mkdir", "chmod"):
            (bin_dir / tool).symlink_to(shutil.which(tool))
        local = home / ".local/bin"
        # Stands in for the installer, which curl writes to its last argument.
        (bin_dir / "curl").write_text(
            "#!/bin/sh\nfor out; do :; done\n"
            f'echo \'mkdir -p {local}; echo "#!/bin/sh" >{local}/uv;'
            f' chmod +x {local}/uv\' >"$out"\n'
        )
        (bin_dir / "curl").chmod(0o755)
        done = subprocess.run(
            [str(bin_dir / "sh"), str(HOOKS / "setup.sh"), *args],
            capture_output=True,
            text=True,
            env={"PATH": str(bin_dir), "HOME": str(home)},
            check=False,
        )
        assert done.returncode == code, done.stderr
        assert (local / "uv").exists() is (code == 0)

    def test_setup_syncs_every_locked_script(self, tmp_path):
        """The setup command fetches the packages for each script with a lock."""
        log = tmp_path / "calls"
        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        (bin_dir / "uv").write_text(f'#!/bin/sh\necho "$@" >> {log}\n')
        (bin_dir / "uv").chmod(0o755)
        subprocess.run(
            [shutil.which("sh"), str(HOOKS / "setup.sh")],
            capture_output=True,
            env={**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"},
            check=True,
        )
        calls = [c for c in log.read_text().splitlines() if c.startswith("sync")]
        synced = {line.split()[-1] for line in calls}
        locks = {str(p)[: -len(".lock")] for p in HOOKS.parent.glob("**/*.py.lock")}
        assert synced == {p for p in locks if "/vale/" not in p}
        assert all("--locked" in line for line in calls)


@pytest.fixture(scope="module")
def ready_cache(tmp_path_factory):
    """Fetch the hook packages into a cache of their own.

    Returns:
        The cache directory.

    """
    cache = tmp_path_factory.mktemp("uv-cache")
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    done = subprocess.run(
        [shutil.which("sh"), str(HOOKS / "setup.sh")],
        capture_output=True,
        text=True,
        env={**env, "UV_CACHE_DIR": str(cache)},
        check=False,
    )
    if done.returncode:
        pytest.skip(f"setup.sh could not fetch the packages: {done.stderr}")
    return cache


@pytest.mark.skipif(shutil.which("uv") is None, reason="needs uv")
class TestCheck:
    """`setup.sh --check` runs the real hook against a real cache."""

    @staticmethod
    def check(cache, *args, **env):
        """Run the check against one cache.

        Returns:
            The finished process.

        """
        return subprocess.run(
            [shutil.which("sh"), str(HOOKS / "setup.sh"), "--check", *args],
            capture_output=True,
            text=True,
            env={**os.environ, "UV_CACHE_DIR": str(cache), **env},
            check=False,
        )

    @pytest.mark.parametrize(("version", "code"), [("3.31.4", 0), ("3.9.0", 1)])
    def test_vale_counts_where_asked(self, ready_cache, tmp_path, version, code):
        """With `--vale`, a release the styles are not tested on fails the check."""
        (tmp_path / "vale").write_text(f"#!/bin/sh\necho vale version {version}\n")
        (tmp_path / "vale").chmod(0o755)
        path = f"{tmp_path}{os.pathsep}{os.environ['PATH']}"
        assert self.check(ready_cache, "--vale", PATH=path).returncode == code
        assert self.check(ready_cache, PATH=path).returncode == 0

    def test_passes_once_the_hook_reports_a_fault(self, ready_cache):
        """A ready machine passes on a report from the hook itself."""
        done = self.check(ready_cache)
        assert done.returncode == 0, done.stdout
        assert "test write: ok" in done.stdout

    def test_passes_where_tmpdir_is_in_a_skipped_folder(self, ready_cache, tmp_path):
        """The test write gets its report under `~/.cache` too."""
        folder = tmp_path / ".cache/tmp"
        folder.mkdir(parents=True)
        # A new `HOME` would hide the Pythons `uv` installed.
        pythons = subprocess.run(
            [shutil.which("uv"), "python", "dir"], capture_output=True, text=True, check=True
        ).stdout.strip()
        done = self.check(
            ready_cache,
            HOME=str(tmp_path),
            TMPDIR=str(folder),
            UV_PYTHON_INSTALL_DIR=pythons,
        )
        assert done.returncode == 0, done.stdout + done.stderr

    def test_fails_where_the_packages_are_missing(self, tmp_path):
        """An empty cache fails, and the check fetches nothing to fix it."""
        for _ in range(2):
            done = self.check(tmp_path / "empty")
            assert done.returncode == 1
            assert "packages: MISSING" in done.stdout


@pytest.mark.skipif(shutil.which("uv") is None, reason="needs uv")
class TestProjectSettings:
    """The hooks run real uv inside a project whose own settings would break it."""

    @staticmethod
    def hook(project, event, payload, cache, **env):
        """Run the `hooks.json` command for one event from inside the project.

        Returns:
            The finished process.

        """
        hooks = json.loads((HOOKS / "hooks.json").read_text())["hooks"]
        base = {
            k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE_", "UV_"))
        }
        base.pop("VIRTUAL_ENV", None)
        return subprocess.run(
            [shutil.which("sh"), "-c", hooks[event][0]["hooks"][0]["command"]],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            cwd=project,
            env={
                **base,
                "UV_CACHE_DIR": str(cache),
                "CLAUDE_PROJECT_DIR": str(project),
                "CLAUDE_PLUGIN_ROOT": str(HOOKS.parent),
                "CLAUDE_PLUGIN_OPTION_HOOK_MODE": "enforce",
                **env,
            },
            check=False,
        )

    def test_blocks_a_bare_number_through_the_gate(self, project, ready_cache):
        """A reply with a bare number and no dash is blocked by the real hook."""
        payload = {"last_assistant_message": "See #12."}
        done = self.hook(project, "Stop", payload, ready_cache)
        assert json.loads(done.stdout)["decision"] == "block", done.stderr

    @staticmethod
    def break_project(project, setting):
        """Give the project one setting that stops a plain `uv run`.

        Returns:
            The env vars the setting needs.

        """
        if setting == "venv":
            return {"VIRTUAL_ENV": str(project / ".venv")}
        if setting == "pin":
            (project / ".python-version").write_text("3.0.1\n")
        return {}

    @pytest.mark.parametrize("setting", ["none", "venv", "pin"])
    def test_the_guard_still_blocks(self, project, tmp_path, ready_cache, setting):
        """The exit 2 of the guard reaches Claude past a missing venv or a pin."""
        env = self.break_project(project, setting)
        payload = {
            "transcript_path": str(write_jsonl(tmp_path / "t.jsonl", CHAT)),
            "tool_name": "Write",
            "tool_input": {"file_path": str(project / "a.md")},
        }
        done = self.hook(project, "PreToolUse", payload, ready_cache, **env)
        assert done.returncode == 2, done.stderr
        assert "Blocked by the say-less plugin" in done.stderr

    @pytest.mark.parametrize("setting", ["none", "venv", "pin"])
    def test_the_report_still_runs(self, project, ready_cache, setting):
        """The report after a write runs past a missing venv or a pin, and the session gives no warning."""
        env = self.break_project(project, setting)
        # `pr.md` gets a report where `TMPDIR` sits in a skipped folder.
        (project / "pr.md").write_text("A reply — here.\n")
        payload = {"tool_input": {"file_path": str(project / "pr.md")}}
        done = self.hook(project, "PostToolUse", payload, ready_cache, **env)
        assert done.returncode == 0, done.stderr
        assert (
            "prose checks"
            in json.loads(done.stdout)["hookSpecificOutput"]["additionalContext"]
        )
        start = self.hook(project, "SessionStart", {}, ready_cache, **env)
        assert not start.stdout.strip()

    def test_missing_packages_never_block(self, project, tmp_path):
        """Without the packages each hook lets the call go ahead, and the session warns."""
        empty = tmp_path / "empty-cache"
        (project / "a.md").write_text("A line.\n")
        payload = {"tool_input": {"file_path": str(project / "a.md")}}
        done = self.hook(project, "PostToolUse", payload, empty)
        assert done.returncode == 1
        assert "setup.sh" in done.stderr
        start = self.hook(project, "SessionStart", {}, empty)
        assert "setup.sh" in json.loads(start.stdout)["systemMessage"]


HEREDOC_COMMIT = """git add -A && git commit -m "$(cat <<'EOF'
Fix the loader

It is really important — rows had no amount.
EOF
)\""""


class TestOutgoingMessages:
    """Commit messages and PR or issue bodies, which no file write carries."""

    @staticmethod
    def payload(project, command):
        """Build a Bash call from a session that has loaded the skill.

        Returns:
            The hook input.

        """
        return {
            "tool_name": "Bash",
            "cwd": str(project),
            "transcript_path": str(write_jsonl(project / "t.jsonl", LOAD, LOADED)),
            "tool_input": {"command": command},
        }

    @pytest.mark.parametrize(
        "command",
        [
            'git commit -m "Fix it — really"',
            HEREDOC_COMMIT,
            'gh pr create --title "Fix" --body "This is really — odd"',
            "gh issue comment 4 --body-file body.md",
            "git commit -F msg.txt",
        ],
    )
    def test_reports_a_message_after_it_goes_out(self, project, command):
        """Build a Bash call from a session that has loaded the skill."""
        (project / "body.md").write_text("A really — odd body.\n")
        (project / "msg.txt").write_text("Fix it — really.\n")
        out = run(
            "prose_after_write.py", self.payload(project, command), project
        ).stdout
        report = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        assert "Amend the commit" in report
        assert "message:" in report

    @pytest.mark.parametrize(
        "command",
        ['git commit -m "Fix the loader"', "git status", "gh pr view 3", "ls commit"],
    )
    def test_is_quiet_on_a_clean_or_silent_command(self, project, command):
        """Reports a message after it goes out."""
        out = run(
            "prose_after_write.py", self.payload(project, command), project
        ).stdout
        assert not out.strip()

    def test_blocks_a_failing_message_under_enforce(self, project):
        """Is quiet on a clean message or a command that sends none."""
        done = run(
            "guard_prose_style.py",
            self.payload(project, HEREDOC_COMMIT),
            project,
            hook_mode="enforce",
        )
        assert done.returncode == 2
        assert "message:" in done.stderr

    def test_passes_a_clean_message_under_enforce(self, project):
        """Blocks a failing message under enforce."""
        done = run(
            "guard_prose_style.py",
            self.payload(project, 'git commit -m "Fix the loader"'),
            project,
            hook_mode="enforce",
        )
        assert done.returncode == 0

    def test_only_reports_under_advise(self, project):
        """Passes a clean message under enforce."""
        done = run(
            "guard_prose_style.py",
            self.payload(project, HEREDOC_COMMIT),
            project,
            hook_mode="advise",
        )
        assert done.returncode == 0
