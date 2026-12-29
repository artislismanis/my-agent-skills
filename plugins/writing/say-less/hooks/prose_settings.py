"""Read the say-less settings a hook runs under.

The project file `.claude/say-less.json` wins over the user setting, and the
user setting wins over the default.
"""

import fnmatch
import importlib.util
import json
import os
import sys
from pathlib import Path

DEFAULTS = {"vale": False, "hook_mode": "advise", "exclude": [], "terms": ""}
MODES = ("off", "advise", "enforce")
PROJECT_FILE = Path(".claude/say-less.json")
# From the home folder.
SCRATCH = (".cache", ".local/state")
CHECKER = Path(__file__).resolve().parent.parent / "skills/prose/scripts/check_prose.py"


def _flag(value: object) -> bool:
    return str(value).strip().lower() in {"true", "1", "yes", "on"}


def _globs(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value]
    text = str(value).strip()
    try:
        parsed = json.loads(text)
    except ValueError:
        parsed = None
    if isinstance(parsed, list):
        return [str(item) for item in parsed]
    return [part.strip() for part in text.replace("\n", ",").split(",") if part.strip()]


def project_dir(payload: dict) -> Path:
    """Find the root of the project the session runs in.

    Returns:
        The project directory.

    """
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or ".")


def load(root: Path) -> dict:
    """Merge the default, the user setting and the project file.

    Returns:
        One value per key of `DEFAULTS`.

    """
    settings = dict(DEFAULTS)
    user = {}
    for key in DEFAULTS:
        value = os.environ.get(f"CLAUDE_PLUGIN_OPTION_{key.upper()}", "")
        if value.strip():
            user[key] = value
    try:
        # utf-8-sig, as Windows editors often start the file with a byte-order mark.
        project = json.loads((root / PROJECT_FILE).read_text(encoding="utf-8-sig"))
    except OSError:
        project = {}
    except ValueError as error:
        print(
            f"say-less: {PROJECT_FILE} is not valid JSON, so its settings are ignored: {error}",
            file=sys.stderr,
        )
        project = {}
    # A mode that is not one of MODES leaves the layer below in place, so a
    # typo in the project file keeps the user's mode.
    for layer in (user, project if isinstance(project, dict) else {}):
        for key, value in layer.items():
            if key == "hook_mode":
                value = str(value).strip().lower()
                if value not in MODES:
                    continue
            if key in DEFAULTS:
                settings[key] = value
    settings["vale"] = _flag(settings["vale"])
    settings["exclude"] = _globs(settings["exclude"])
    settings["terms"] = str(settings["terms"]).strip()
    return settings


def load_terms(root: Path, settings: dict) -> tuple[list[str], str]:
    """Read the repo list of terms the checks leave alone.

    Returns:
        The terms, one per line of the file, and a warning where the file did
        not load. A warning comes with an empty list.

    """
    if not settings["terms"]:
        return [], ""
    try:
        text = (root / settings["terms"]).read_text(encoding="utf-8-sig")
    except (OSError, ValueError) as error:
        return (
            [],
            f"say-less: the terms file `{settings['terms']}` did not load, so the list is dropped: {error}",
        )
    return [line.strip() for line in text.splitlines() if line.strip()], ""


def relative(path: Path, root: Path) -> Path:
    """Give the path from the project root where it sits under it.

    Returns:
        The path from the root, or the path unchanged.

    """
    try:
        return path.resolve().relative_to(root.resolve())
    except ValueError:
        return path


def excluded(path: Path, root: Path, settings: dict) -> bool:
    """Say whether a glob in `exclude` matches the path.

    Returns:
        True where the hook leaves the file alone.

    """
    name = relative(path, root).as_posix()
    return any(fnmatch.fnmatch(name, glob) for glob in settings["exclude"])


def scratch(path: Path) -> bool:
    """Say whether the file is a scratch file or tool state.

    The plugin README lists the folders and the names that still get a report.

    Returns:
        True where the report after a write leaves the file alone.

    """
    real = path.resolve()
    if real.name == "pr.md" or fnmatch.fnmatch(real.name, "pr-*.md"):
        return False
    for name in SCRATCH:
        folder = (Path.home() / name).resolve()
        if real.is_relative_to(folder):
            return not any(
                (parent / ".git").exists()
                for parent in real.parents
                if parent.is_relative_to(folder)
            )
    return False


def read_payload() -> dict | None:
    """Read the hook input from standard input.

    Returns:
        The parsed input, or None where it does not parse.

    """
    try:
        payload = json.loads(sys.stdin.read())
    except ValueError:
        return None
    return payload if isinstance(payload, dict) else None


def load_checker():
    """Import the checker, which sits in the skill and outside any package.

    Returns:
        The checker module.

    """
    spec = importlib.util.spec_from_file_location("check_prose", CHECKER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def block() -> int:
    """Mark the call as blocked for `gate.sh`.

    uv exits 2 as well where it cannot start Python. The gate passes exit 2 on
    only where this mark is in the file at `SAY_LESS_BLOCKED`.

    Returns:
        The exit code that blocks the call.

    """
    path = os.environ.get("SAY_LESS_BLOCKED")
    if path:
        Path(path).write_text("block\n")
    return 2
