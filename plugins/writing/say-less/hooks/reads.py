"""Tell a shell command that only reads from one that may write.

The guard holds a command where this module finds no proof that it reads. A
command missing from a list costs one refusal.
"""

import re

# `shlex` drops new lines and quoting. Text with no match here, such as `$(`,
# stays held.
# Drop the file name after `<` too, or `< ls rm a` passes as `ls`.
TOKEN = re.compile(
    r"""(?P<space>[ \t]+)
    |(?P<glue>\\\n)
    |(?P<quiet>(?:\d*|&)>>?[ \t]*/dev/null(?![^\s;&|])|\d*>&\d(?![^\s;&|]))
    |(?P<input><(?![<>(&])[ \t]*
        (?:'[^']*'|"(?:\\.|\$(?![(\[])|[^"\\$`])*"
        |\\[^\n]|\$\{\w+\}|\$\w|[^\s'"\\$`;&|<>()])+
        (?![^\s;&|<>]))
    |(?P<join>&&|\|\||[;|\n])
    |'(?P<single>[^']*)'
    |"(?P<double>(?:\\.|\$(?![(\[])|[^"\\$`])*)"
    |(?P<plain>(?:\\[^\n]|\$\{\w+\}|\$(?![(\[{'"])|[^\s'"\\$`;&|<>()])+)
    """,
    re.VERBOSE,
)
# The shell turns `{-o,x}` into two words, and `-{n..o}` into `-n -o`.
# `\0` stands for quoted, escaped or `${x}` text, which can hide the dots.
BRACES = re.compile(
    r"\{\S*,\S*\}|\{[^\s{}]*(?:[\0$]|(?<!\d)\.\.|\.\.(?!-?\d))[^\s{}]*\}"
)
ASSIGNMENT = re.compile(r"[A-Za-z_]\w*\+?=")
# A prefix such as `GIT_EXTERNAL_DIFF=x git diff` runs `x`.
HARMLESS_PREFIX = ("LC_ALL=", "LANG=")
OPENERS = frozenset({"do", "then", "else", "elif", "if", "while", "until", "!"})

PLAIN_READS = re.compile(
    r"\[|basename|cat|cd|cmp|column|comm|cut|dirname|du|echo|false|grep|head|ls|nl"
    r"|paste|printf|pwd|read|readlink|realpath|rev|seq|sleep|stat|tail|test|tr|true"
    r"|wc|which"
)
ADDRESS = r"(?:\d+|\$|/(?:\\.|[^/\\])*/)"
PRINT = rf"(?:{ADDRESS}(?:,(?:{ADDRESS}|\+\d+))?)?p"
SED_SCRIPT = re.compile(rf"{PRINT}(?:[ \t]*;[ \t]*{PRINT})*[ \t]*;?")
SED_FLAGS = re.compile(r"-[nErs]*")
SED_EXPRESSION = re.compile(r"-[nErs]*e")
# A flag missing here lets a write through.
WRITING_FLAGS = {
    "find": re.compile(r"-(?:exec|ok|delete|fprint|fls)"),
    "sort": re.compile(r"-[A-Za-z]*o|--(?:o|co)"),
    "rg": re.compile(r"--(?:pre|hostname-bin)"),
}

GIT_READS = re.compile(
    r"blame|cat-file|describe|diff|grep|log|ls-files|ls-tree|merge-base|rev-list"
    r"|rev-parse|shortlog|show|status"
)
# These can write too. Only the forms below count as reads.
GIT_READ_FORMS = {
    "branch": {(), ("-a",), ("-r",), ("-v",), ("-vv",), ("--show-current",)},
    "remote": {(), ("-v",)},
    "stash": {("list",)},
    "worktree": {("list",), ("list", "--porcelain")},
}
GH_READS = {
    "issue": {"list", "status", "view"},
    "label": {"list"},
    "gist": {"view"},
    "pr": {"checks", "diff", "list", "status", "view"},
    "project": {"view"},
    "release": {"list", "view"},
    "repo": {"view"},
    "ruleset": {"view"},
    "run": {"list", "view"},
    "stack": {"view"},
    "workflow": {"list", "view"},
}
# Add no flag here that sends a field or sets the method.
GH_API_FLAGS = re.compile(
    r"--(?:cache|header|hostname|include|jq|paginate|silent|slurp|template)|-[Hiqt]"
)


def _commands(line: str, *, unescape: bool) -> list[list[str]] | None:
    commands: list[list[str]] = [[]]
    word = None
    bare = ""
    at = 0
    while at < len(line):
        if word is None and line[at] == "#":
            at = len(line) if (end := line.find("\n", at)) < 0 else end
            continue
        found = TOKEN.match(line, at)
        if found is None:
            return None
        at = found.end()
        kind = found.lastgroup
        if kind in {"single", "double", "plain"}:
            text = found[kind]
            if kind == "plain":
                bare += re.sub(r"\\.|\$\{\w+\}", "\0", text)
                if unescape:
                    text = re.sub(r"\\(.)", r"\1", text)
            else:
                bare += "\0"
            word = (word or "") + text
        elif kind != "glue":
            bare += " "
            if word is not None:
                commands[-1].append(word)
                word = None
            if kind == "join":
                commands.append([])
    if word is not None:
        commands[-1].append(word)
    return None if BRACES.search(bare) else commands


def _git_reads(args: list[str]) -> bool:
    while args[:1] == ["--no-pager"] or (args[:1] == ["-C"] and len(args) > 1):
        args = args[1 if args[0] == "--no-pager" else 2 :]
    if not args:
        return False
    sub, *rest = args
    # Git takes a long flag cut short, such as `--outp=x`.
    if any(arg.startswith("--ou") and arg != "--ours" for arg in rest):
        return False
    if sub == "grep" and any(re.match(r"-[A-Za-z]*O|--op", arg) for arg in rest):
        return False
    return GIT_READS.fullmatch(sub) is not None or tuple(rest) in GIT_READ_FORMS.get(
        sub, ()
    )


def _past_repo(args: list[str]) -> list[str]:
    while args and args[0].startswith(("-R", "--repo")):
        args = args[2 if args[0] in {"-R", "--repo"} else 1 :]
    return args


def _gh_reads(args: list[str]) -> bool:
    args = _past_repo(args)
    if args[:1] == ["api"]:
        flags = (arg.partition("=")[0] for arg in args if arg.startswith("-"))
        return all(map(GH_API_FLAGS.fullmatch, flags))
    group, rest = args[:1], _past_repo(args[1:])
    return bool(group and rest) and rest[0] in GH_READS.get(group[0], ())


def _sed_reads(args: list[str]) -> bool:
    # GNU sed takes a flag after the file names, so every argument counts.
    flags, scripts, words = [], [], []
    rest = iter(args)
    for arg in rest:
        if SED_EXPRESSION.fullmatch(arg):
            flags.append(arg[:-1])
            scripts.append(next(rest, ""))
        elif arg.startswith("-"):
            flags.append(arg)
        else:
            words.append(arg)
    scripts = scripts or words[:1]
    return (
        all(map(SED_FLAGS.fullmatch, flags))
        and any("n" in flag for flag in flags)
        and bool(scripts)
        and all(map(SED_SCRIPT.fullmatch, scripts))
    )


def _reads(words: list[str]) -> bool:
    while words and words[0] in OPENERS:
        words = words[1:]
    while words and words[0].startswith(HARMLESS_PREFIX):
        words = words[1:]
    if all(ASSIGNMENT.match(word) for word in words):
        return True
    name, *args = words
    if name in {"for", "done", "fi"}:
        return name == "for" or not args
    if name == "git":
        return _git_reads(args)
    if name == "gh":
        return _gh_reads(args)
    if name == "sed":
        return _sed_reads(args)
    # `uniq` writes to its second file name.
    if name == "uniq":
        return all(arg.startswith("-") for arg in args)
    if name in WRITING_FLAGS:
        return not any(WRITING_FLAGS[name].match(arg) for arg in args)
    return PLAIN_READS.fullmatch(name) is not None


def only_reads(command: str) -> bool:
    """Say whether every part of a shell command is one known to only read.

    Returns:
        False where any part writes, or is one the lists here do not hold.

    """
    # Judge both spellings, or `A\=x` passes as an assignment.
    for unescape in (False, True):
        commands = _commands(command, unescape=unescape)
        if commands is None or not all(map(_reads, commands)):
            return False
    return True
