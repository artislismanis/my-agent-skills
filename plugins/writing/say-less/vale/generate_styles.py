"""Write the SayLess Vale style from the word lists of the say-less prose skill.

The skill keeps the tables a writer reads. This turns the same tables into the
rules Vale runs, so one edit changes both.
"""

# /// script
# requires-python = ">=3.12"
# dependencies = ["markdown-it-py==4.2.0"]
# ///

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STYLE = ROOT / "styles/SayLess"
# The checker reads the references, so the rules come from its patterns.
_SPEC = importlib.util.spec_from_file_location(
    "check_prose", ROOT.parent / "skills/prose/scripts/check_prose.py"
)
check_prose = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(check_prose)

# The checker rules that swap a word rather than cut one.
SWAPS = frozenset({"Long word", "Spelling"})
MARKER = "# --- generated levels ---"
STYLES = frozenset(
    {
        "SayLess",
        "AiTells",
        "ai-tells",
        "proselint",
        "alex",
        "write-good",
        "Google",
    },
)
OFF = frozenset(
    {
        # Our wording wins over both of these.
        "AiTells.NeverTag",
        "ai-tells.BareNames",
        # Bans every form of "to be", which is no rule of ours.
        "write-good.E-Prime",
        # A thing here holds and carries, which the project style asks for.
        "ai-tells.BareHolds",
        "ai-tells.FigurativeCarries",
        "ai-tells.FigurativeHolds",
        # Flags failure, hook, fire and dead.
        "alex.ProfanityUnlikely",
        # Rules new in the 2026-12 package releases that repeat a check
        # already on, or misfire on docs. Adverbs repeats AiTells.Adverb,
        # EmDashUsage repeats SayLess.EmDash, Gendered repeats GenderBias.
        "write-good.Adverbs",
        "ai-tells.EmDashUsage",
        "alex.Gendered",
        # Code blocks keep the width the code has.
        "Google.CodeLineLength",
        # Scores such as 4/5 and paths are not a slash between words.
        "Google.Slashes",
        # Markdown source keeps straight quotes.
        "proselint.CurlyQuotes",
        # The same passive voice `Google.Passive` reports, twice over.
        "write-good.Passive",
        "AiTells.Passive",
        # Google asks for the contraction and the comma; we rule the other way.
        "Google.Contractions",
        "Google.OxfordComma",
        "Google.Parens",
        # American punctuation and spelling, against the British default here.
        "Google.Quotes",
        "Google.Spelling",
        # Google's vocabulary, not ours. It asks for "select" where the
        # thing meant is a user's click.
        "Google.WordListCase",
        # A sentence that leads with a count is the rule on specificity at
        # work. "Ten rows in the batch are ten records" states the number.
        "ai-tells.CataphoricForecasting",
        # Seven of its hits here were "it is". None named a real fault.
        "write-good.TooWordy",
        # Fires on prose about the file in front of the reader, never a link.
        "AiTells.LinkText",
        # A skill description lists what the skill does, and three is the
        # count.
        "ai-tells.VerbTricolon",
        # Both read the `allowed-tools` frontmatter of a skill, where `--` is
        # CLI syntax and the path is a tool permission.
        "ai-tells.DoubleHyphen",
        "AiTells.FilePath",
        # Duplicates Google.Colons by its own header, and `nonword: true`
        # stops the project vocabulary exempting a proper noun.
        "ai-tells.ColonUsage",
        # Both read one negative as a fault. SayLess.Negations counts them per
        # sentence, and SayLess.HiddenClause catches the relative clause these
        # two found by accident.
        "ai-tells.NegatedObject",
        "ai-tells.NegatedSubject",
    },
)
# The rules the team took. A hit fails a build.
ERROR = frozenset(
    {
        "AiTells.Adverb",
        "AiTells.EpigramContrast",
        "Google.Acronyms",
        "Google.Anthropomorphism",
        "Google.Colons",
        "Google.ExcessiveClaims",
        "Google.FirstPerson",
        "Google.Headings",
        "Google.Latin",
        "Google.LyHyphens",
        "Google.Passive",
        "Google.Ranges",
        "Google.Semicolons",
        "Google.Timeless",
        "Google.Units",
        "Google.We",
        "Google.Will",
        "Google.WordList",
        "SayLess.BannedPhrases",
        "SayLess.BritishSpelling",
        "SayLess.Commas",
        "SayLess.DenseParagraph",
        "SayLess.EmDash",
        "SayLess.HiddenClause",
        "SayLess.PlainLanguage",
        "SayLess.Readable",
        "SayLess.SentenceLength",
        "SayLess.SetPhrases",
        "ai-tells.AnthropomorphicCognition",
        "ai-tells.AnthropomorphicJustification",
        "ai-tells.BareReaches",
        "ai-tells.ConsequenceClause",
        "ai-tells.ContrastiveNegation",
        "ai-tells.EnforcementMetaphors",
        "ai-tells.EvasionMetaphors",
        "ai-tells.ExplainerHeadings",
        "ai-tells.ExplainerLeads",
        "ai-tells.FigurativeEarns",
        "ai-tells.FigurativeIdioms",
        "ai-tells.FigurativeLands",
        "ai-tells.FigurativeLives",
        "ai-tells.FigurativeMints",
        "ai-tells.FigurativeNouns",
        "ai-tells.FigurativeOwns",
        "ai-tells.FigurativeReaches",
        "ai-tells.FigurativeSettles",
        "ai-tells.FigurativeShape",
        "ai-tells.FigurativeSits",
        "ai-tells.FigurativeStays",
        "ai-tells.FigurativeSweeps",
        "ai-tells.FigurativeWins",
        "ai-tells.FigurativeWorth",
        "ai-tells.FillerIntensifier",
        "ai-tells.HouseStyle",
        "ai-tells.LabelAndExplain",
        "ai-tells.MicDrop",
        "ai-tells.MortalityMetaphors",
        "ai-tells.NegatedPair",
        "ai-tells.NounString",
        "ai-tells.ParallelStaccato",
        "ai-tells.RestatementMarkers",
        "ai-tells.RhetoricalDevices",
        "ai-tells.SemicolonUsage",
        "ai-tells.ServesAsDodge",
        "ai-tells.ShipOveruse",
        "ai-tells.StackedAnaphora",
        "ai-tells.UniversalSubject",
        "alex.Ablist",
        "alex.Condescending",
        "alex.ProfanityMaybe",
        "write-good.So",
        "write-good.Weasel",
    },
)
# A rule switched off for one file alone. Everywhere else it still reports.
SCOPED = {
    # A reviewer signs these boxes, so first person is the point of them.
    ".github/PULL_REQUEST_TEMPLATE.md": {"Google.FirstPerson": "NO"},
    # This file keeps the section titles the Claude Code convention asks for.
    "CLAUDE.md": {"Google.Headings": "NO"},
}


def quote(text: str) -> str:
    """Write text as a single-quoted YAML scalar.

    Returns:
        The quoted text.

    """
    return "'{}'".format(text.replace("'", "''"))


def write_rule(name: str, head: list[str], body: list[str]) -> int:
    """Write one rule file and say how many entries it holds.

    Returns:
        The number of entries written.

    """
    (STYLE / f"{name}.yml").write_text(
        "\n".join([*head, *sorted(body)]) + "\n", encoding="utf-8"
    )
    return len(body)


def rule_head(extends: str, message: str, *, cased: bool) -> list[str]:
    """Write the lines every generated rule opens with.

    The checker's patterns carry their own word boundaries, so `nonword`
    stops Vale wrapping them in a second pair that a phrase ending in a colon
    or a full stop can never meet.

    Returns:
        The opening lines.

    """
    return [
        f"extends: {extends}",
        f'message: "{message}"',
        "level: warning",
        f"ignorecase: {'false' if cased else 'true'}",
        "nonword: true",
    ]


def swap_rule(name: str, message: str, patterns: list[check_prose.Pattern]) -> int:
    """Write one substitution rule from the checker's swaps.

    Returns:
        The number of swaps written.

    """
    swaps = {
        quote(p.regex.pattern): quote(p.replacement) for p in patterns if p.replacement
    }
    return write_rule(
        name,
        [*rule_head("substitution", message, cased=False), "swap:"],
        [f"  {key}: {value}" for key, value in swaps.items()],
    )


def existence_rule(
    name: str, message: str, patterns: list[check_prose.Pattern], *, cased: bool
) -> int:
    """Write one existence rule from the checker's phrases.

    Returns:
        The number of tokens written.

    """
    tokens = {f"  - {quote(p.regex.pattern)}" for p in patterns if p.cased == cased}
    return write_rule(
        name,
        [*rule_head("existence", message, cased=cased), "tokens:"],
        list(tokens),
    )


def style_dirs() -> list[Path]:
    """List the directory of each style under `styles`.

    Returns:
        One directory per style, in name order.

    Raises:
        SystemExit: where a style directory is missing from the checkout.

    """
    found = {path.name: path for path in STYLE.parent.iterdir() if path.is_dir()}
    missing = sorted(STYLES - set(found))
    if missing:
        message = f"These vendored styles are missing: {missing}"
        raise SystemExit(message)
    return [found[name] for name in sorted(STYLES)]


def levels_block(level: str) -> int:
    """Set the level of every rule of every style in `.vale.ini`.

    The sets above are the one source of each level. The run reads none of
    the block back. A level edited in `.vale.ini` goes on the next run.

    Returns:
        The number of rules written.

    Raises:
        SystemExit: where a set names a rule no style holds.

    """
    config = ROOT / ".vale.ini"
    text = config.read_text(encoding="utf-8")
    head = text.split(MARKER, 1)[0].rstrip()
    names = [
        f"{style.name}.{rule.stem}"
        for style in style_dirs()
        for rule in sorted(style.glob("*.yml"))
    ]
    named = OFF | ERROR | {name for rules in SCOPED.values() for name in rules}
    unknown = sorted(named - set(names))
    if unknown:
        message = f"These rules are in no style: {unknown}"
        raise SystemExit(message)
    rules = [
        f"{name} = {'NO' if name in OFF else 'error' if name in ERROR else level}"
        for name in names
    ]
    scoped: list[str] = []
    for path, overrides in sorted(SCOPED.items()):
        scoped += ["", f"[{path}]"]
        scoped += [f"{name} = {value}" for name, value in sorted(overrides.items())]
    body = "\n".join(
        [
            head,
            "",
            MARKER,
            "# Written by vale/generate_styles.py. A rule the team took reads",
            "# error and fails a build. A rule it rejected reads NO, with the",
            "# reason in the OFF set. The rest warn and advise a writer. Change",
            "# a level in the ERROR or OFF set. The next run rewrites this block.",
            *sorted(rules),
            *scoped,
        ],
    )
    config.write_text(body + "\n", encoding="utf-8")
    return len(rules)


def main() -> int:
    """Write every generated rule of the SayLess style.

    The checker reads the references, so Vale and the checker match the same
    words. A contextual pattern needs a reader's call, so no rule holds it.

    Returns:
        0 once the files are written.

    """
    STYLE.mkdir(parents=True, exist_ok=True)
    certain = [p for p in check_prose.load_patterns() if not p.contextual]
    by_rule: dict[str, list[check_prose.Pattern]] = {}
    for pattern in certain:
        by_rule.setdefault(pattern.rule, []).append(pattern)
    phrases = [p for rule, group in by_rule.items() if rule not in SWAPS for p in group]
    plain = swap_rule(
        "PlainLanguage", "Say '%s' rather than '%s'.", by_rule["Long word"]
    )
    spelling = swap_rule(
        "BritishSpelling", "British spelling: '%s', not '%s'.", by_rule["Spelling"]
    )
    banned = existence_rule("BannedPhrases", "Cut '%s'.", phrases, cased=False)
    openers = existence_rule("SetPhrases", "Cut '%s'.", phrases, cased=True)
    written = levels_block("warning")
    print(
        f"PlainLanguage {plain}, BritishSpelling {spelling}, "
        f"BannedPhrases {banned}, SetPhrases {openers}, levels {written}",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
