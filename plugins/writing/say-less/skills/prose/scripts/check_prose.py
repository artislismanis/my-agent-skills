"""Report house-style violations a fixed word list can find.

The patterns come from banned-phrases.md, british-english.md and
plain-language.md at runtime, so adding a banned word to one of those means
editing the reference and nothing else. The other reference files hold
patterns a literal matcher cannot express. A Python file is read for its
strings and comments alone.
"""

# `uv run` needs this block to run the checker outside the project's environment.
# /// script
# requires-python = ">=3.12"
# dependencies = ["markdown-it-py==4.2.0"]
# ///

import argparse
import ast
import contextlib
import io
import json
import re
import sys
import tokenize
from pathlib import Path

from markdown_it import MarkdownIt

REFERENCES = Path(__file__).resolve().parent.parent / "references"

# Sections that catalogue the rules rather than obey them, skipped when reading
# a reference for patterns and when checking a file of this plugin. A user doc
# or a reply with the same heading still gets every check.
SKIPPED_SECTIONS = frozenset(
    {
        "When to add to this list",
        "Where to keep American",
        "Idioms",
        "The rules a checker cannot read",
    },
)

# Product names such as Unity Catalog keep the American spelling.
ALLOWED_AMERICAN = frozenset({"catalog"})

# Every entry in these reads as a banned tell in one context and as ordinary
# English in another, so a hit is a question rather than a finding.
CONTEXTUAL_SECTIONS = frozenset({"Lazy extremes", "Transitional language"})

# A trailing parenthetical usually names the context the word is banned in,
# which narrows the ban. These give the reason instead, so the ban still bites.
RATIONALE_QUALIFIERS = frozenset(
    {"redundant", "delete", "delete or rewrite", "state the reason directly"},
)

# A banned word reaches the page inflected far more often than in the base
# form the reference tables list, so match the stem plus an ending. A long
# word takes the verb and plural endings alone, so "implement" still leaves
# "implementation" alone.
VERB_ENDINGS = ("s", "es", "ed", "ing")
NOUN_ENDINGS = (*VERB_ENDINGS, "er", "ers", "ation", "ations")

# Phrases whose banned sense needs one neighbour ruled out. Each sits in front
# of the phrase, so it holds whatever ending the phrase takes.
EXCEPTIONS = {
    # "rather than" is a comparison, not the intensifier the guide bans.
    "rather": r"(?!rather\s+than)",
    # Inflecting "math" would flag "maths", which is the form the swap asks for.
    "math": r"(?!maths\b)",
}

# CommonMark decides which lines are code, as every renderer of the page does.
MARKDOWN = MarkdownIt("commonmark")
# A code span closes on a run of as many backticks as opened it, so ``a ` b``
# is one span.
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
HEADING = re.compile(r"^#{1,6}(?:\s|$)")
# A quotation of six words or fewer names a phrase, and a longer one is prose.
# No letter or digit touches its outer edge, so an inch mark opens nothing.
QUOTED = re.compile(
    r'(?<![A-Za-z0-9])(?:"[^"\s]+(?:\s+[^"\s]+){0,5}"'
    r"|\u201c[^\u201d\s]+(?:\s+[^\u201d\s]+){0,5}\u201d)(?![A-Za-z0-9])"
)
# A docstring fence pairs with the next one and masks the prose between them,
# so the fences go first and the prose stays in the scan.
TRIPLE_QUOTE = re.compile(r'"""|\'\'\'')
# The prefix and quotes round a Python string literal.
STRING_OPEN = re.compile(r'[rRbBuUfF]*("""|\'\'\'|"|\')')
BULLET = re.compile(r"^\s*([-*]|\d+\.)\s")
TABLE_ROW = re.compile(r"^\|(?P<left>[^|]+)\|(?P<right>[^|]+)\|\s*$")
QUALIFIER = re.compile(r"\s*\([^)]*\)\s*$")
WORDS = re.compile(r"[A-Za-z][A-Za-z'-]*")
# The bullets write a placeholder as "[X]" and the tables as a bare "X".
PLACEHOLDER = re.compile(r"(?<![A-Za-z\[])X(?![A-Za-z\]])")
# A range takes "to", so an en dash has no use left in prose.
DASHES = {"Em dash": "\u2014", "En dash": "\u2013"}
# The possessive belongs to people and teams, so an inanimate owner is a
# rewrite: of, to, for or in.
POSSESSIVE = re.compile(r"\b([A-Za-z][A-Za-z-]*)['\u2019]s\b")
# These take 's as a contraction of is or has, never as a possessive.
CONTRACTIONS = frozenset(
    {"it", "that", "there", "what", "here", "who", "he", "she", "let", "everything"},
)
# Verbs that need a mind behind them, so an inanimate subject in front of one
# is false agency. Decide, know and tell stay off: a rule decides, a doc knows
# a fact, and "tell" is as often a noun.
MINDED = (
    "search|searches|searched|want|wants|wanted|think|thinks|thought|"
    "believe|believes|choose|chooses|chose|remember|remembers|"
    "agree|agrees|refuse|refuses|learn|learns|learnt|"
    "understand|understands|prefer|prefers|intend|intends"
)
FALSE_AGENCY = re.compile(
    r"\b(?:the|a|an|one|each|every|this|that|its|their)\s+"
    r"([a-z][a-z-]*)\s+(?:that\s+|which\s+)?"
    rf"(?:{MINDED})\b",
    re.IGNORECASE,
)
# An artefact takes no action, so the subject alone decides these. Job, query
# and app stay off, because those run.
INERT = "report|request|poc|document|dashboard|ticket|spec|figure|table|file|page"
ACTS = (
    "prints|printed|presents|presented|shows|showed|displays|displayed|"
    "names|named|covers|covered|calculates|calculated|computes|computed|"
    "counts|counted"
)
INERT_AGENCY = re.compile(
    r"\b(?:the|a|an|one|each|every|this|that|its|their)\s+"
    r"(?:[A-Za-z][A-Za-z-]*\s+){0,2}"
    rf"(?:{INERT})\s+(?:that\s+|which\s+)?({ACTS})\b",
    re.IGNORECASE,
)
# An -s verb doubles as a plural noun, and a preposition or a form of be after
# one settles it: "the file names in the volume" is a list of names. A past
# tense reads only one way, so it keeps the hit.
NOUN_READING = re.compile(
    r"^\s+(?:in|on|of|for|to|from|at|by|with|and|or)\b",
)
# Subjects that own a possessive and hold an intention, names excepted: nothing
# in the text separates a person from a product, so a name reports either way.
ANIMATE = frozenset(
    {
        "analyst",
        "anyone",
        "author",
        "buyer",
        "caller",
        "consumer",
        "customer",
        "dealer",
        "developer",
        "else",
        "engineer",
        "everyone",
        "owner",
        "people",
        "person",
        "reader",
        "requester",
        "reviewer",
        "someone",
        "team",
        "user",
        "visitor",
        "writer",
    },
)
# A phrase cannot run past a heading, a table row or the next bullet, so each
# of those starts a fresh block.
BREAK = re.compile(r"^#{1,6}(?:\s|$)|^\s*\||^\s*([-*]|\d+\.)\s")


class Pattern:
    """One banned string and how to report it."""

    def __init__(
        self,
        phrase: str,
        rule: str,
        *,
        contextual: bool,
        cased: bool,
        endings: tuple[str, ...] = (),
        replacement: str = "",
    ) -> None:
        """Build a matcher for one phrase.

        Args:
            phrase: the literal string to find.
            rule: the category name shown in the report.
            contextual: whether the phrase has legitimate uses.
            cased: whether capitalisation is part of the tell, as it is for a
                rhetorical flourish like "Full stop." against "a full stop".
            endings: the endings a single word also matches with, as a
                spelling swap must to catch "optimized" as well as "optimize".
            replacement: the words a swap offers in place of the phrase.

        """
        self.phrase = phrase
        self.rule = rule
        self.contextual = contextual
        self.cased = cased
        self.replacement = replacement
        stem, forms = phrase, [""]
        # An entry such as "canceled" is already inflected.
        if endings and " " not in phrase and not phrase.endswith(("ed", "ing")):
            stem, forms = inflect(phrase, endings)
        body = EXCEPTIONS.get(phrase.lower(), "")
        body += (
            re.escape(PLACEHOLDER.sub("[X]", stem))
            .replace(r"\[X\]", r"\S+")
            # A reference writes the straight apostrophe, and pasted text
            # often carries the typographic one.
            .replace("'", "['\u2019]")
        )
        if forms != [""]:
            body += "(?:" + "|".join(forms) + ")"
        lead = r"\b" if phrase[0].isalnum() else ""
        # Match whole words, so "implement" leaves "implementation" alone.
        tail = r"\b" if phrase[-1].isalnum() else ""
        self.regex = re.compile(lead + body + tail, 0 if cased else re.IGNORECASE)


def inflect(word: str, endings: tuple[str, ...]) -> tuple[str, list[str]]:
    """Split a word into the stem its endings attach to and the forms they make.

    A final "e" drops before an ending, and a final "y" after a consonant turns
    to "ie", so "modify" matches "modified" and "methodology" "methodologies".

    Returns:
        The stem, and every ending the stem takes, the bare word's included.

    """
    if word.endswith("ly"):
        return word, [""]
    if word.endswith("e"):
        return word[:-1], ["e", *endings]
    if re.search(r"[^aeiou]y$", word):
        swaps = {"s": "ies", "es": "ies", "ed": "ied", "ing": "ying"}
        forms = ["y", *(swaps.get(ending, "i" + ending) for ending in endings)]
        return word[:-1], list(dict.fromkeys(forms))
    return word, ["", *endings]


def without_code(text: str) -> str:
    """Blank out code blocks and code spans, keeping each line at its length.

    Returns:
        The lines joined by newlines, with code turned to spaces.

    """
    lines = _lines(text)
    code = code_lines(text)
    kept = [" " * len(line) if i in code else line for i, line in enumerate(lines)]
    for block in _blocks(text):
        masked = mask(" ".join(raw for _, raw in block), quotes=False)
        for number, raw in block:
            kept[number - 1], masked = masked[: len(raw)], masked[len(raw) + 1 :]
    return "\n".join(kept)


def drop_skipped_sections(text: str) -> str:
    """Blank the lines of any section that catalogues the rules.

    Returns:
        The text with those lines emptied, so line numbers still hold.

    """
    out: list[str] = []
    skipping = False
    lines = _lines(text)
    # A shell comment in a fence is no heading, so it ends no section.
    code = code_lines(text)
    for index, line in enumerate(lines):
        if index not in code and HEADING.match(line):
            skipping = line.lstrip("#").strip() in SKIPPED_SECTIONS
        out.append("" if skipping else line)
    return "\n".join(out)


def _sections(path: Path) -> list[tuple[str, list[str]]]:
    """Split a markdown file into heading and body-line pairs.

    Returns:
        One entry per heading, in file order.

    """
    out: list[tuple[str, list[str]]] = []
    heading = ""
    body: list[str] = []
    text = path.read_text(encoding="utf-8-sig")
    lines = _lines(text)
    # A shell comment in a fence is no heading, as in `drop_skipped_sections`.
    code = code_lines(text)
    for index, line in enumerate(lines):
        if index not in code and HEADING.match(line):
            out.append((heading, body))
            heading = line.lstrip("#").strip()
            body = []
        else:
            body.append(line)
    out.append((heading, body))
    return out


def _split_qualifier(item: str) -> tuple[str, bool]:
    """Strip a trailing parenthetical and say whether it narrows the ban.

    Returns:
        The phrase without the parenthetical, and whether the phrase has
        legitimate uses outside the context the parenthetical names.

    """
    note = QUALIFIER.search(item)
    if not note:
        return item, False
    reason = note.group().strip().strip("()").strip().lower()
    return item[: note.start()], reason not in RATIONALE_QUALIFIERS


def _parse_bullets(path: Path) -> list[Pattern]:
    """Read banned phrases from a file of bulleted lists.

    Returns:
        One pattern per phrase found.

    """
    found: list[Pattern] = []
    for heading, lines in _sections(path):
        if heading in SKIPPED_SECTIONS:
            continue
        section_contextual = heading in CONTEXTUAL_SECTIONS
        for line in lines:
            if not BULLET.match(line):
                continue
            item, qualified = _split_qualifier(BULLET.sub("", line).strip())
            # A trailing ellipsis says the phrase runs on, so it is no part of
            # the text to match.
            item = re.sub(r'\.\.\.("?)$', r"\1", item)
            contextual = section_contextual or qualified
            for part in item.split(" / "):
                phrase = part.strip().strip('"')
                if not phrase:
                    continue
                # A quoted entry is a set phrase, and its capitalisation is
                # part of what makes it a tell.
                if '"' in part:
                    found.append(
                        Pattern(phrase, heading, contextual=contextual, cased=True),
                    )
                else:
                    found.extend(
                        Pattern(
                            word.strip(),
                            heading,
                            contextual=contextual,
                            cased=False,
                        )
                        for word in phrase.split(",")
                        if word.strip()
                    )
    return found


def _parse_tables(path: Path, rule: str) -> list[Pattern]:
    """Read banned words from the left column of two-column tables.

    Returns:
        One pattern per left-hand cell the right-hand cell asks you to change.

    """
    found: list[Pattern] = []
    for heading, lines in _sections(path):
        if heading in SKIPPED_SECTIONS:
            continue
        for line in lines:
            row = TABLE_ROW.match(line)
            if not row:
                continue
            cell = row.group("left").strip()
            if not cell or set(cell) <= {"-", " "} or cell.lower() == "american":
                continue
            if cell.lower() in {"avoid", "pattern", "context", "need"}:
                continue
            word, contextual = _split_qualifier(cell)
            word = word.strip().strip("`")
            # A cell holding only a parenthetical leaves nothing to match.
            if (
                not word
                or word.lower() in ALLOWED_AMERICAN
                or (" " in word and rule == "Spelling")
            ):
                continue
            # A row whose replacement keeps the word, or offers it as an
            # alternative, is not asking for a swap.
            if word.lower() in {w.lower() for w in WORDS.findall(row.group("right"))}:
                continue
            found.append(
                Pattern(
                    word,
                    rule,
                    contextual=contextual,
                    cased=False,
                    endings=NOUN_ENDINGS if rule == "Spelling" else VERB_ENDINGS,
                    replacement=row.group("right").strip(),
                ),
            )
    return found


def load_patterns() -> list[Pattern]:
    """Build the pattern list from the skill's reference files.

    Returns:
        Every pattern, both certain and contextual, one per phrase.

    """
    parsed = [
        *_parse_bullets(REFERENCES / "banned-phrases.md"),
        *_parse_tables(REFERENCES / "british-english.md", "Spelling"),
        *_parse_tables(REFERENCES / "plain-language.md", "Long word"),
    ]
    # A phrase listed in two files must not report twice, and must not report
    # once as certain and once as contextual. The stricter tier wins. A cased
    # phrase matches other text than the word in lower case, so both stay.
    kept: dict[str, Pattern] = {}
    for pattern in parsed:
        key = pattern.phrase if pattern.cased else pattern.phrase.lower()
        seen = kept.get(key)
        if seen is None or (seen.contextual and not pattern.contextual):
            kept[key] = pattern
    return list(kept.values())


def mask(text: str, *, quotes: bool = True) -> str:
    """Blank out code spans and quoted material, keeping the text length.

    Returns:
        The text with those spans replaced by spaces.

    """
    text = TRIPLE_QUOTE.sub("   ", text)
    for pattern in (INLINE_CODE, QUOTED) if quotes else (INLINE_CODE,):
        text = pattern.sub(lambda m: " " * len(m.group()), text)
    return text


def python_prose(text: str) -> str:
    """Keep the strings and comments of a Python source and blank the code.

    Docstrings, messages and the SQL comments in the DDL job are all prose.

    Returns:
        The source with the code blanked, so line numbers still hold. Each line
        loses its indent too, or the checker reads a docstring in a function as
        an indented code block. Source that does not parse keeps the comments
        before the fault and no strings, since a string cannot be told from code.

    """
    tokens: list[tokenize.TokenInfo] = []
    with contextlib.suppress(SyntaxError, tokenize.TokenError):
        tokens.extend(tokenize.generate_tokens(io.StringIO(text).readline))
    try:
        nodes = ast.walk(ast.parse(text))
    except SyntaxError:
        nodes = iter(())
    # `ast` and `tokenize` count only newlines, but `splitlines` also breaks on
    # a form feed.
    lines = text.split("\n")
    kept = [" " * len(line) for line in lines]

    def keep(start: tuple[int, int], end: tuple[int, int]) -> None:
        for number in range(start[0], end[0] + 1):
            line = lines[number - 1]
            low = start[1] if number == start[0] else 0
            high = end[1] if number == end[0] else len(line)
            kept[number - 1] = (
                kept[number - 1][:low] + line[low:high] + kept[number - 1][high:]
            )

    def column(number: int, byte_offset: int) -> int:
        # `ast` counts a column in UTF-8 bytes and `lines` holds characters.
        return len(lines[number - 1].encode()[:byte_offset].decode())

    for node in nodes:
        # A string with no space is a key, a field name or a pattern, so code.
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and any(char.isspace() for char in node.value)
        ):
            start = column(node.lineno, node.col_offset)
            end = column(node.end_lineno, node.end_col_offset)
            # `mask` reads a double-quoted run as a quotation and blanks it, so
            # the delimiters stay behind. A part of an f-string has none.
            opening = STRING_OPEN.match(lines[node.lineno - 1], start)
            if opening and lines[node.end_lineno - 1].endswith(
                opening.group(1), 0, end
            ):
                start = opening.end()
                end -= len(opening.group(1))
            keep((node.lineno, start), (node.end_lineno, end))
    for token in tokens:
        if token.type == tokenize.COMMENT:
            # Every leading hash goes too, or the checker reads `## Idioms` as a
            # heading and skips the rest of the file.
            marker = len(token.string) - len(token.string.lstrip("# \t"))
            keep((token.start[0], token.start[1] + marker), token.end)
    return "\n".join(line.lstrip() for line in kept)


def _lines(text: str) -> list[str]:
    """Split text into lines as CommonMark counts them.

    `splitlines` also breaks on a form feed or a line separator, which would
    push every later hit onto the wrong line.

    Returns:
        The lines, a lone carriage return counted as a break.

    """
    return re.sub(r"\r\n?", "\n", text).split("\n")


def code_lines(text: str) -> set[int]:
    """Find the lines inside code blocks, the fences included.

    A fence that never closes runs to the end of the text, as CommonMark reads it.

    Returns:
        The index of each such line.

    """
    return {
        index
        for token in MARKDOWN.parse(text)
        if token.type in {"fence", "code_block"} and token.map
        for index in range(*token.map)
    }


def _blocks(text: str) -> list[list[tuple[int, str]]]:
    """Group prose into the runs of lines a hard wrap can break a phrase across.

    Returns:
        One list of line number and text pairs per block, code fences dropped.

    """
    blocks: list[list[tuple[int, str]]] = []
    current: list[tuple[int, str]] = []
    lines = _lines(text)
    code = code_lines(text)
    for number, raw in enumerate(lines, 1):
        in_code = number - 1 in code
        starts_block = in_code or not raw.strip() or BREAK.match(raw)
        if starts_block and current:
            blocks.append(current)
            current = []
        if in_code or not raw.strip():
            continue
        current.append((number, raw))
    if current:
        blocks.append(current)
    return blocks


def _join(block: list[tuple[int, str]]) -> tuple[str, list[tuple[int, int]]]:
    """Join a block into one line, so a wrapped phrase reads as one string.

    Returns:
        The joined text, and the offset each source line starts at.

    """
    offsets: list[tuple[int, int]] = []
    parts: list[str] = []
    at = 0
    for number, raw in block:
        # The continuation of a wrapped line carries an indent the phrase does
        # not, so the joined text keeps single spaces between words.
        piece = raw.strip()
        offsets.append((at, number))
        parts.append(piece)
        at += len(piece) + 1
    return " ".join(parts), offsets


def _line_of(offsets: list[tuple[int, int]], position: int) -> int:
    """Map a position in a joined block back to its source line.

    Returns:
        The line number.

    """
    return next(number for at, number in reversed(offsets) if position >= at)


def _possessives(
    text: str, offsets: list[tuple[int, int]]
) -> list[tuple[int, str, str, bool]]:
    """Find the possessives an inanimate owner takes.

    Returns:
        One contextual hit per possessive worth a second look.

    """
    hits: list[tuple[int, str, str, bool]] = []
    for match in POSSESSIVE.finditer(text):
        owner = match.group(1).lower()
        if owner in CONTRACTIONS or owner in ANIMATE:
            continue
        line = _line_of(offsets, match.start())
        hits.append((line, "Possessive", match.group(), True))
    return hits


def _false_agency(
    text: str, offsets: list[tuple[int, int]]
) -> list[tuple[int, str, str, bool]]:
    """Find the inanimate subjects taking a verb that needs a mind.

    Returns:
        One contextual hit per subject worth a second look.

    """
    hits: list[tuple[int, str, str, bool]] = []
    for match in FALSE_AGENCY.finditer(text):
        if match.group(1).lower() in ANIMATE:
            continue
        line = _line_of(offsets, match.start())
        hits.append((line, "False agency", match.group().strip(), True))
    return hits


def _inert_agency(
    text: str, offsets: list[tuple[int, int]]
) -> list[tuple[int, str, str, bool]]:
    """Find the artefacts handed an action they cannot take.

    Returns:
        One hit per artefact in front of a verb.

    """
    hits: list[tuple[int, str, str, bool]] = []
    for match in INERT_AGENCY.finditer(text):
        plural = match.group(1).lower().endswith("s")
        if plural and NOUN_READING.match(text[match.end() :]):
            continue
        line = _line_of(offsets, match.start())
        hits.append((line, "False agency", match.group().strip(), False))
    return hits


def _lines_with(
    regex: re.Pattern[str], text: str, offsets: list[tuple[int, int]]
) -> set[int]:
    """Find which of a block's source lines a pattern matches on.

    Returns:
        The number of every line holding a match.

    """
    return {_line_of(offsets, match.start()) for match in regex.finditer(text)}


def _dashes(
    text: str, offsets: list[tuple[int, int]]
) -> list[tuple[int, str, str, bool]]:
    """Find the em and en dashes in a block with its code masked.

    Returns:
        One hit per line and dash.

    """
    return [
        (number, rule, dash, False)
        for rule, dash in DASHES.items()
        for number in _lines_with(re.compile(dash), text, offsets)
    ]


def dashes(text: str) -> list[tuple[int, str, str, bool]]:
    """Find the em and en dashes outside code, and nothing else.

    Returns:
        Tuples of line number, rule, dash and False.

    """
    hits: list[tuple[int, str, str, bool]] = []
    for block in _blocks(text):
        joined, offsets = _join(block)
        hits.extend(_dashes(mask(joined, quotes=False), offsets))
    return hits


def check(text: str, patterns: list[Pattern]) -> list[tuple[int, str, str, bool]]:
    """Find every pattern hit in the text.

    Returns:
        Tuples of line number, rule, phrase and whether the hit is contextual.

    """
    hits: list[tuple[int, str, str, bool]] = []
    for block in _blocks(text):
        joined, offsets = _join(block)
        masked = mask(joined)
        # Quoting names a banned word without using it, but a quoted dash
        # still lands on the page.
        hits.extend(_dashes(mask(joined, quotes=False), offsets))
        hits.extend(_possessives(masked, offsets))
        hits.extend(_false_agency(masked, offsets))
        hits.extend(_inert_agency(masked, offsets))
        for pattern in patterns:
            hits.extend(
                (number, pattern.rule, pattern.phrase, pattern.contextual)
                for number in _lines_with(pattern.regex, masked, offsets)
            )
    return hits


def catalogues(path: Path) -> bool:
    """Say whether the file is a reference that lists the banned strings.

    The shape of the path decides, so a checkout of this repo counts as much
    as the installed copy.

    Returns:
        True for a file under the skill's references.

    """
    return path.resolve().parent.match("skills/prose/references")


def ours(path: Path) -> bool:
    """Say whether the file belongs to a copy of this plugin.

    The nearest plugin manifest above the file decides, so a user folder that
    happens to be named say-less still gets every check.

    Returns:
        True for a file of this plugin, installed or checked out.

    """
    for folder in path.resolve().parents:
        manifest = folder / ".claude-plugin/plugin.json"
        if manifest.is_file():
            try:
                return (
                    json.loads(manifest.read_text(encoding="utf-8")).get("name")
                    == "say-less"
                )
            except (OSError, ValueError, AttributeError):
                return False
    return False


def check_file(
    path: Path, patterns: list[Pattern], terms: tuple[str, ...] = ()
) -> list[tuple[int, str, str, bool]] | None:
    """Check one file, a Python file for its strings and comments alone.

    A hit on a phrase in `terms` is dropped.

    Returns:
        The hits, or None for a file that catalogues the banned strings.

    """
    if catalogues(path):
        return None
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix in {".py", ".pyi"}:
        text = python_prose(text)
    if ours(path):
        text = drop_skipped_sections(text)
    listed = {term.casefold() for term in terms}
    return [hit for hit in check(text, patterns) if hit[2].casefold() not in listed]


def format_hit(name: str, hit: tuple[int, str, str, bool]) -> str:
    """Write one hit as a report line.

    Returns:
        The line.

    """
    number, rule, phrase, contextual = hit
    tier = "check" if contextual else "cut"
    return f"{name}:{number}: [{tier}] {rule}: {phrase}"


def report(
    name: str, hits: list[tuple[int, str, str, bool]], *, show_all: bool
) -> tuple[int, int]:
    """Print the hits for one source.

    Returns:
        How many hits were printed, and how many were held back.

    """
    shown = [h for h in hits if show_all or not h[3]]
    for hit in sorted(shown):
        print(format_hit(name, hit))
    return len(shown), len(hits) - len(shown)


def main() -> int:
    """Run the checker over the given files or standard input.

    Returns:
        0 once the report is printed. This reports; it does not gate. An
        invocation naming no source exits 2 through argparse, so a mistyped
        command cannot read as a clean run.

    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="*", type=Path, help="files to check")
    parser.add_argument("--stdin", action="store_true", help="read prose from stdin")
    parser.add_argument(
        "--all",
        action="store_true",
        help="include context-dependent hits that need a human call",
    )
    args = parser.parse_args()
    if not args.paths and not args.stdin:
        parser.error("name at least one file, or pass --stdin")

    patterns = load_patterns()
    total = hidden = 0
    if args.stdin:
        shown, held = report(
            "stdin", check(sys.stdin.read(), patterns), show_all=args.all
        )
        total += shown
        hidden += held
    for path in args.paths:
        try:
            hits = check_file(path, patterns)
        except (OSError, UnicodeDecodeError) as err:
            # One bad path must not throw away the reports already gathered.
            print(f"{path}: skipped, {err}")
            continue
        if hits is None:
            print(f"{path}: skipped, this file catalogues the banned strings")
            continue
        shown, held = report(str(path), hits, show_all=args.all)
        total += shown
        hidden += held

    print(f"\n{total} hit{'' if total == 1 else 's'}")
    if hidden:
        print(f"{hidden} context-dependent hidden. Run with --all to see them.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
