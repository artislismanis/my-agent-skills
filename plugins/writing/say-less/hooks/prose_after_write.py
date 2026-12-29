# /// script
# requires-python = ">=3.12"
# dependencies = ["markdown-it-py==4.2.0"]
# ///
"""Report the prose checks on a Markdown or Python file after a write.

Runs where the `hook_mode` setting is `advise` or `enforce`. It reports and never
blocks.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import outgoing
import prose_settings

PLUGIN = Path(__file__).resolve().parent.parent
VALE_CONFIG = PLUGIN / "vale/.vale.ini"
# The vendored styles are tested on this release. Another one can read a rule
# differently, so the hook warns about it.
VALE_RELEASE = "3.31"
INSTALL = "Install it with `uv tool install vale==3.31.0 && vale --version`."
# The checker reports these word lists and dashes itself, so Vale leaves them out.
VALE_FILTER = (
    '.Name not in ["SayLess.BannedPhrases", "SayLess.SetPhrases", '
    '"SayLess.PlainLanguage", "SayLess.BritishSpelling", "SayLess.EmDash", '
    '"Google.EmDash", "ai-tells.EmDashUsage", "AiTells.Dash"]'
)


def run(command: list[str], cwd: Path) -> str:
    """Run one check and keep what it prints.

    Returns:
        The standard output, or empty where the run fails.

    """
    try:
        done = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout


def vale(path: Path, root: Path, terms: list[str] | None = None) -> str:
    """Run Vale on the file, or say why it could not run.

    Returns:
        Up to twelve lines of findings.

    """
    binary = shutil.which("vale")
    if binary is None:
        return f"say-less: `vale` is on, but Vale is not installed, so it did not run. {INSTALL}"
    # The version check runs beside the lint, so it adds no wait.
    with ThreadPoolExecutor() as pool:
        release = pool.submit(run, [binary, "--version"], root)
        lines = lint(binary, path, root, terms)
        found = re.search(r"\d+\.\d+\.\d+", release.result())
    if isinstance(lines, str):
        return lines
    version = found.group() if found else ""
    if version and not version.startswith(f"{VALE_RELEASE}."):
        lines.append(
            f"say-less: Vale {version} is installed, and the styles are tested "
            f"on {VALE_RELEASE}. {INSTALL}"
        )
    return "\n".join(lines)


def terms_config(terms: list[str], folder: Path) -> Path:
    """Write a Vale config that reads the terms beside the `SayLess` words.

    Vale finds a vocabulary only under its styles folder, and the plugin folder
    is shared. So the folder holds links to the plugin styles and one new list.
    Vale reads each line of a list as a regex, so each term is escaped.

    Returns:
        The path of the config.

    Raises:
        ValueError: The Vale config names no vocabulary to add to.

    """
    styles = folder / "styles"
    vocabularies = styles / "config/vocabularies"
    vocabularies.mkdir(parents=True)
    for entry in (VALE_CONFIG.parent / "styles").iterdir():
        if entry.name != "config":
            (styles / entry.name).symlink_to(entry)
    for entry in (VALE_CONFIG.parent / "styles/config/vocabularies").iterdir():
        (vocabularies / entry.name).symlink_to(entry)
    (vocabularies / "RepoTerms").mkdir()
    (vocabularies / "RepoTerms/accept.txt").write_text(
        "".join(re.escape(term) + "\n" for term in terms), encoding="utf-8"
    )
    text = VALE_CONFIG.read_text(encoding="utf-8")
    if "Vocab = SayLess\n" not in text:
        raise ValueError("the Vale config names no vocabulary")
    config = folder / ".vale.ini"
    config.write_text(
        text.replace("Vocab = SayLess\n", "Vocab = SayLess, RepoTerms\n").replace(
            "StylesPath = styles\n", f"StylesPath = {styles}\n", 1
        ),
        encoding="utf-8",
    )
    return config


def lint(
    binary: str, path: Path, root: Path, terms: list[str] | None = None
) -> list[str] | str:
    """Run Vale on the file.

    Returns:
        Up to twelve lines of findings, or the reason Vale did not run.

    """
    with tempfile.TemporaryDirectory() as folder:
        config, note = VALE_CONFIG, ""
        if terms:
            try:
                config = terms_config(terms, Path(folder))
            except (OSError, ValueError) as error:
                note = f"say-less: the terms list did not load into Vale, so it is dropped: {error}"
        lines = _lint(binary, path, root, config)
    if isinstance(lines, list) and note:
        lines.append(note)
    return lines


def _lint(binary: str, path: Path, root: Path, config: Path) -> list[str] | str:
    """Run Vale with one config.

    Returns:
        Up to twelve lines of findings, or the reason Vale did not run.

    """
    try:
        done = subprocess.run(
            [
                binary,
                f"--config={config}",
                f"--filter={VALE_FILTER}",
                "--output=line",
                str(path),
            ],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return "say-less: Vale did not run."
    # Vale exits 1 on findings and 2 on a runtime error, such as a bad config.
    if done.returncode not in {0, 1}:
        error = next(
            (line for line in (done.stderr + done.stdout).splitlines() if line.strip()),
            f"exit code {done.returncode}",
        )
        return f"say-less: Vale failed: {error.strip()}"
    return done.stdout.splitlines()[:12]


def checker(check_prose, path: Path, root: Path, terms: list[str] | None = None) -> str:
    """Run the word-list checker on the file.

    Returns:
        Up to six of the hits it says to cut.

    """
    try:
        hits = check_prose.check_file(
            root / path, check_prose.load_patterns(), tuple(terms or ())
        )
    # Any fault, such as a RecursionError from ast on deep nesting, would drop
    # the report from Vale beside it.
    except Exception:
        return ""
    cut = sorted(hit for hit in hits or [] if not hit[3])
    return "\n".join(check_prose.format_hit(str(path), hit) for hit in cut[:6])


def check_message(message: str, root: Path, settings: dict) -> str:
    """Run the checks on the prose a command sent out.

    Returns:
        The findings, with the temporary path named `message`.

    """
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "message.md"
        path.write_text(message + "\n", encoding="utf-8")
        check_prose = prose_settings.load_checker()
        terms, warning = prose_settings.load_terms(root, settings)
        reports = [warning, checker(check_prose, path, root, terms)]
        if settings["vale"]:
            reports.append(vale(path, root, terms))
        report = "\n".join(part for part in reports if part.strip())
        return report.replace(str(path), "message")


def report_message(payload: dict, root: Path, settings: dict) -> int:
    """Report the checks on a commit message or a PR or issue body just sent.

    Returns:
        0 always. The report goes out as JSON.

    """
    command = (payload.get("tool_input") or {}).get("command") or ""
    cwd = Path(payload.get("cwd") or root)
    message = outgoing.text(command, cwd)
    if not message:
        return 0
    report = check_message(message, root, settings)
    if not report:
        return 0
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUse",
                    "additionalContext": "The prose checks on the message this command "
                    "sent report the lines below. Amend the commit, or edit the PR or "
                    "issue, to fix them:\n" + report,
                },
            },
        ),
    )
    return 0


def main() -> int:
    """Report the checks on the file just written.

    Returns:
        0 always. The report goes out as JSON.

    """
    payload = prose_settings.read_payload()
    if payload is None:
        return 0
    root = prose_settings.project_dir(payload)
    settings = prose_settings.load(root)
    if settings["hook_mode"] == "off":
        return 0
    if payload.get("tool_name") == "Bash":
        return report_message(payload, root, settings)
    target = (payload.get("tool_input") or {}).get("file_path") or ""
    path = Path(target)
    if path.suffix not in {".md", ".py"} or not path.is_file():
        return 0
    if prose_settings.excluded(path, root, settings) or prose_settings.scratch(path):
        return 0

    # Vale matches a `[path]` section in its config against the path it is
    # given, so an absolute one skips the rules for one file.
    path = prose_settings.relative(path, root)
    # The checker always runs. Vale adds its own rules on top where it is on,
    # and neither waits for the other.
    check_prose = prose_settings.load_checker()
    terms, warning = prose_settings.load_terms(root, settings)
    with ThreadPoolExecutor() as pool:
        jobs = [pool.submit(checker, check_prose, path, root, terms)]
        # The Vale config holds rules for Markdown alone. A reference lists the
        # banned strings, so Vale would flag every entry.
        if (
            settings["vale"]
            and path.suffix == ".md"
            and not check_prose.catalogues(root / path)
        ):
            jobs.append(pool.submit(vale, path, root, terms))
        reports = [warning, *(job.result() for job in jobs)]
    report = "\n".join(part for part in reports if part.strip())
    if not report:
        return 0
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUse",
                    "additionalContext": "The prose checks on this file report:\n"
                    + report,
                },
            },
        ),
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        # Fail open: a fault in the hook must not interrupt a write.
        sys.exit(0)
