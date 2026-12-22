# /// script
# requires-python = ">=3.12"
# dependencies = ["markdown-it-py==4.2.0"]
# ///
"""Block a write, or a command that may write prose, until the skill loads.

Such a command names git, gh, gs or a prose file. Known reads pass.

Once it has loaded, block a commit message or a PR or issue body that fails the checker.

Runs only where the `hook_mode` setting is `enforce`.
"""

import json
import re
import sys
import tempfile
from pathlib import Path

import outgoing
import prose_settings
import reads

SKILLS = frozenset({"prose", "say-less:prose"})
# The user loads the skill by typing it as a slash command too.
SLASH = re.compile(r"<command-name>/(say-less:)?prose</command-name>")

# These tools write commit, PR and comment bodies. A list of the commands that
# write missed a form at each review. `reads.py` lists the reads instead.
# A session loads the skill once and the block ends. A slash after the name
# makes it a directory, such as ~/git/repo. A colon or a hyphen after gh or gs
# makes it a bucket or a branch, such as gs://bucket or gh-pages.
TOOL = re.compile(r"(?<![\w.])(git(?![\w/])|g[hs](?![\w/:-]))")
# A shell write, such as a heredoc, `sed -i` or `tee`, goes round the Write
# tool. A list of the forms that write would miss one. Naming the file is
# enough, unless the command only reads.
PROSE_FILE = re.compile(r"\.(?:md|py)\b")

BLOCKED = """Blocked by the say-less plugin, which runs with `hook_mode` set to `enforce`.

This call may write prose, such as docs, comments or commit messages. It is a file write, or a shell command not known to only read. Such a command names git, gh, git-spice, or a Markdown or Python file. Load the say-less:prose skill, then repeat the call:
  Skill(skill="say-less:prose")

The style covers code comments, docstrings, commit bodies and PR
descriptions, whatever the size of the change. The hook stops blocking once
the skill has loaded."""


MESSAGE_BLOCKED = """Blocked by the say-less plugin, which runs with `hook_mode` set to `enforce`.

The message this command sends fails the prose checks. Fix these, then repeat the call:
"""


def names_a_tool(command: str) -> bool:
    """Say whether a shell command names git, gh, git-spice or a prose file anywhere.

    Returns:
        True where the command names one of them, quoted or not.

    """
    return TOOL.search(command) is not None or PROSE_FILE.search(command) is not None


def skill_loaded(transcript: Path) -> bool:
    """Find a Skill call or slash command for say-less:prose in the transcript.

    One tool result is one JSONL line, so a text match would span unrelated
    content. A live transcript can end mid-line, so a bad line is skipped. A
    long session writes megabytes, so a line without the name or the id of a
    pending call goes unparsed. A Skill call counts once its result lands
    without error: a denied or failed call loaded nothing. A Skill call with no
    result and no user entry after it counts too, as the hook runs before the
    result of a load sent in the same message as the gated call.

    Returns:
        True once the skill has loaded.

    """
    pending: set[str] = set()
    open_call = False
    with transcript.open(encoding="utf-8", errors="replace") as lines:
        for line in lines:
            if (
                not open_call
                and "prose" not in line
                and not any(i in line for i in pending)
            ):
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if entry.get("type") == "user":
                open_call = False
            content = (entry.get("message") or {}).get("content")
            if isinstance(content, str):
                content = [{"type": "text", "text": content}]
            if not isinstance(content, list):
                continue
            for block in content:
                if not isinstance(block, dict):
                    continue
                # A typed slash command lands as a string today, and as a text
                # block where the turn carries more than the command.
                if (
                    block.get("type") == "text"
                    and entry.get("type") == "user"
                    and SLASH.search(block.get("text") or "")
                ):
                    return True
                if (
                    block.get("type") == "tool_use"
                    and block.get("name") == "Skill"
                    and (block.get("input") or {}).get("skill") in SKILLS
                    and block.get("id")
                ):
                    pending.add(block["id"])
                    open_call = True
                elif (
                    block.get("type") == "tool_result"
                    and block.get("tool_use_id") in pending
                    and not block.get("is_error")
                ):
                    return True
    return open_call


def main() -> int:
    """Decide whether the call goes ahead.

    Returns:
        2 to block the call, else 0.

    """
    payload = prose_settings.read_payload()
    if payload is None:
        return 0
    root = prose_settings.project_dir(payload)
    settings = prose_settings.load(root)
    if settings["hook_mode"] != "enforce":
        return 0

    tool = payload.get("tool_name", "")
    tool_input = payload.get("tool_input") or {}
    if tool in {"Write", "Edit", "NotebookEdit"}:
        target = tool_input.get("file_path") or tool_input.get("notebook_path")
        if target and prose_settings.excluded(Path(target), root, settings):
            return 0
    else:
        command = tool_input.get("command", "") if tool == "Bash" else ""
        if not names_a_tool(command) or reads.only_reads(command):
            return 0

    if not payload.get("transcript_path"):
        return 0
    transcript = Path(payload["transcript_path"])
    # The call from a subagent arrives with the parent transcript while its own
    # record sits beside it. A load in either counts, so an agent that runs
    # git needs the Skill tool, as prose-review has, or the parent's load.
    readable = [transcript]
    agent = payload.get("agent_id")
    if agent:
        folder = transcript.with_suffix("") / "subagents"
        readable.append(folder / f"agent-{agent}.jsonl")
    if transcript.is_file() and not any(
        path.is_file() and skill_loaded(path) for path in readable
    ):
        print(BLOCKED, file=sys.stderr)
        return prose_settings.block()
    if tool == "Bash":
        return check_message(tool_input.get("command", ""), payload, root, settings)
    return 0


def check_message(command: str, payload: dict, root: Path, settings: dict) -> int:
    """Block a commit message or a PR or issue body that fails the checker.

    Returns:
        2 to block the call, else 0.

    """
    message = outgoing.text(command, Path(payload.get("cwd") or root))
    if not message:
        return 0
    check_prose = prose_settings.load_checker()
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "message.md"
        path.write_text(message + "\n", encoding="utf-8")
        terms, _ = prose_settings.load_terms(root, settings)
        hits = (
            check_prose.check_file(path, check_prose.load_patterns(), tuple(terms))
            or []
        )
        cut = sorted(hit for hit in hits if not hit[3])
        lines = [check_prose.format_hit("message", hit) for hit in cut[:8]]
    if not lines:
        return 0
    print(MESSAGE_BLOCKED + "\n".join(lines), file=sys.stderr)
    return prose_settings.block()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        # Fail open: a fault in the hook must not block every write.
        sys.exit(0)
