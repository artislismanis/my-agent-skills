# /// script
# requires-python = ">=3.12"
# dependencies = ["markdown-it-py==4.2.0"]
# ///
"""Hold a reply with a dash or a bare ticket number for one rewrite.

Runs only where the `hook_mode` setting is `enforce`.
"""

import json
import re
import sys

import prose_settings

NUMBER = re.compile(
    r"(?:\b(?i:PRs?|pull[ \t]+requests?)[ \t]+#?"
    r"|(?<![^\s(\[*_\"'`|])(?<!\]\()(?!(?<=\b[Tt]he )#1\b)#)"
    r"([0-9]+)\b(?!\.[0-9])"
)
TITLE_AFTER = re.compile(
    r"[*_`]*(?:\]\([^)\s]*\))?[*_]*[ \t]*(?:[,:(|]|-(?=[ \t])|(?=[\"\u201c]))[ \t]*"
    r"(?!(?:and |or )?(?:PRs? |pull requests? )?#?[0-9])[\"\u201c'`*_\[]*[^\W\d_]"
)
TITLE_BEFORE = re.compile(
    r"\w[^\w\s]*[ \t]+\((?:(?:work item|ticket|issue) )?$", re.IGNORECASE
)


def bare_numbers(check_prose, reply: str) -> list[str]:
    """Find each number whose first use has no title beside it.

    A first use inside code counts, so a later use of that number passes too.

    Returns:
        Each such number as the reply writes it, in order.

    """
    reply = re.sub(r"\r\n?", "\n", reply)
    prose = check_prose.without_code(reply)
    seen: set[str] = set()
    bare: list[str] = []
    for match in NUMBER.finditer(reply):
        if match[1] in seen:
            continue
        seen.add(match[1])
        before = reply[: match.start()].rpartition("\n")[2]
        if (
            prose[match.start() : match.end()].strip()
            and not TITLE_AFTER.match(reply, match.end())
            and not TITLE_BEFORE.search(before)
        ):
            bare.append(match[0])
    return bare


def main() -> int:
    """Block the stop once where the reply breaks the style.

    Returns:
        0 always. The block goes out as JSON.

    """
    payload = prose_settings.read_payload()
    if payload is None:
        return 0
    settings = prose_settings.load(prose_settings.project_dir(payload))
    # One block a turn: a second pass would loop on a reply the model keeps.
    if settings["hook_mode"] != "enforce" or payload.get("stop_hook_active"):
        return 0
    reply = payload.get("last_assistant_message") or ""
    # The checker holds the dash rule and the code it skips, so a reply and a
    # file break it alike. Quoted code or output keeps its dashes, since a
    # rewrite cannot remove them. It loads here, inside the fail-open handler.
    check_prose = prose_settings.load_checker()
    found = {hit[1] for hit in check_prose.dashes(reply)}
    # The word cap is a judgement the reader makes, and a hook that counts it
    # blocks a reply that one fact forces past the line.
    faults = [
        f"An {rule[:2].lower()} dash. Use a full stop, a comma or, in a range, to."
        for rule in check_prose.DASHES
        if rule in found
    ]
    faults += [
        f"{number} has no title. At its first use, write the title after it."
        for number in bare_numbers(check_prose, reply)
    ]
    if not faults:
        return 0
    reason = "The reply breaks the house style:\n" + "".join(
        f"  - {fault}\n" for fault in faults
    )
    print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        # Fail open: a fault in the hook must not hold a turn open.
        sys.exit(0)
