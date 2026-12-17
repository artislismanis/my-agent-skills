"""Find the prose a shell command sends out: a commit message, or a PR or issue body.

Neither ever lands in a file the Write tool sees, so the write hooks would miss it.
"""

import re
import shlex
from pathlib import Path

# Claude writes a long message as "$(cat <<'EOF' ... EOF)" inside one argument.
HEREDOC = re.compile(r"\A\$\(cat <<-?\s*'?(\w+)'?\s*\n(.*?)\n\s*\1\s*\)\Z", re.S)
# The forms that send prose, and the flags that carry it inline or in a file.
GIT = ({"-m", "--message"}, {"-F", "--file"})
GH = ({"-b", "--body", "-t", "--title"}, {"-F", "--body-file"})
GH_WRITES = {
    ("pr", "create"),
    ("pr", "edit"),
    ("pr", "comment"),
    ("pr", "review"),
    ("issue", "create"),
    ("issue", "edit"),
    ("issue", "comment"),
}


def _unwrap(value: str) -> str:
    found = HEREDOC.match(value.strip())
    return found.group(2) if found else value


def _read(name: str, cwd: Path) -> str:
    if name == "-":
        return ""
    try:
        return (cwd / name).read_text(encoding="utf-8")
    except OSError:
        return ""


def _collect(
    words: list[str], inline: set[str], files: set[str], cwd: Path
) -> list[str]:
    parts = []
    i = 0
    while i < len(words):
        word = words[i]
        flag, _, value = word.partition("=")
        if value and flag in inline | files:
            pair = (flag, value)
        elif word in inline | files and i + 1 < len(words):
            pair = (word, words[i + 1])
            i += 1
        else:
            i += 1
            continue
        flag, value = pair
        parts.append(_unwrap(value) if flag in inline else _read(value, cwd))
        i += 1
    return parts


def text(command: str, cwd: Path) -> str:
    """Give the prose a command sends out, or nothing where it sends none.

    Returns:
        The message or body, one part to a paragraph.

    """
    try:
        words = shlex.split(command, comments=False, posix=True)
    except ValueError:
        return ""
    parts = []
    # A chain such as `git add -A && git commit -m ...` runs each part.
    segment: list[str] = []
    for word in [*words, "&&"]:
        if word in {"&&", "||", ";", "|"}:
            if len(segment) > 1 and segment[0] == "git" and "commit" in segment[1:4]:
                parts += _collect(segment, *GIT, cwd)
            elif (
                len(segment) > 2
                and segment[0] == "gh"
                and tuple(segment[1:3]) in GH_WRITES
            ):
                parts += _collect(segment, *GH, cwd)
            segment = []
        else:
            segment.append(word)
    return "\n\n".join(part.strip() for part in parts if part.strip())
