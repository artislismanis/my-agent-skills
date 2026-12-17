"""Tests for the generator of the SayLess Vale style."""

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "generate_styles.py"


def load_generator():
    """Import the generator, which sits outside the wheel package.

    Returns:
        The imported module.

    """
    spec = importlib.util.spec_from_file_location("generate_styles", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["generate_styles"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def generator():
    """Provide the generator module.

    Returns:
        The imported module.

    """
    return load_generator()


def pattern(generator, phrase, **options):
    """Build one checker pattern.

    Returns:
        The pattern.

    """
    options.setdefault("contextual", False)
    options.setdefault("cased", False)
    return generator.check_prose.Pattern(phrase, "Test", **options)


class TestSwapRule:
    """A swap carries the checker's own pattern and its replacement."""

    def test_writes_the_pattern_and_the_replacement(self, generator, tmp_path):
        """The key is the checker's regex, so Vale and the checker match alike."""
        generator.STYLE = tmp_path
        modify = pattern(
            generator,
            "modify",
            endings=generator.check_prose.VERB_ENDINGS,
            replacement="change",
        )
        generator.swap_rule("Test", "m", [modify])
        written = (tmp_path / "Test.yml").read_text()
        assert f"  '{modify.regex.pattern}': 'change'" in written
        assert "nonword: true" in written

    def test_keeps_the_placeholder_a_pattern(self, generator, tmp_path):
        """The X of a phrase matches any word, never the letter x."""
        generator.STYLE = tmp_path
        swap = pattern(generator, "the creation of X", replacement="creating X")
        generator.swap_rule("Test", "m", [swap])
        assert r"the\ creation\ of\ \S+" in (tmp_path / "Test.yml").read_text()


class TestExistenceRule:
    """A token is the checker's regex, so its boundaries hold in Vale."""

    def test_keeps_a_phrase_ending_in_punctuation(self, generator, tmp_path):
        """No word boundary follows a colon, so none is added after one."""
        generator.STYLE = tmp_path
        generator.existence_rule(
            "Test", "m", [pattern(generator, "Hint:", cased=True)], cased=True
        )
        written = (tmp_path / "Test.yml").read_text()
        assert "  - '\\bHint:'" in written
        assert "nonword: true" in written

    def test_splits_on_case(self, generator, tmp_path):
        """A cased rule holds only the cased phrases."""
        generator.STYLE = tmp_path
        phrases = [
            pattern(generator, "Full stop.", cased=True),
            pattern(generator, "just"),
        ]
        assert generator.existence_rule("Test", "m", phrases, cased=True) == 1

    def test_doubles_an_apostrophe(self, generator, tmp_path):
        """A single-quoted YAML scalar escapes a quote by doubling it."""
        generator.STYLE = tmp_path
        generator.existence_rule(
            "Test",
            "m",
            [pattern(generator, "Here's the thing:", cased=True)],
            cased=True,
        )
        assert "Here[''\u2019]s" in (tmp_path / "Test.yml").read_text()


class TestLevelsBlock:
    """Each run writes the block from the sets in the generator."""

    @staticmethod
    def _styles(generator, root: Path) -> None:
        """Write one rule file for every style under the root."""
        for name in generator.STYLES:
            (root / "styles" / name).mkdir(parents=True)
            (root / "styles" / name / "Rule.yml").write_text("extends: existence")
        (root / "styles/Google/Spelling.yml").write_text("extends: existence")
        generator.OFF = frozenset({"Google.Spelling"})
        generator.ERROR = frozenset()
        generator.SCOPED = {}

    def test_writes_a_rule_in_error_as_error(self, generator, tmp_path):
        """A rule the team took fails a build."""
        self._styles(generator, tmp_path)
        generator.ROOT = tmp_path
        generator.STYLE = tmp_path / "styles/SayLess"
        generator.ERROR = frozenset({"alex.Rule"})
        (tmp_path / ".vale.ini").write_text("[*.md]\n")
        generator.levels_block("warning")
        written = (tmp_path / ".vale.ini").read_text()
        assert "alex.Rule = error" in written
        assert "proselint.Rule = warning" in written

    def test_overwrites_a_level_set_in_the_config(self, generator, tmp_path):
        """The sets in the generator are the one source, so a hand edit goes."""
        self._styles(generator, tmp_path)
        generator.ROOT = tmp_path
        generator.STYLE = tmp_path / "styles/SayLess"
        generator.ERROR = frozenset()
        (tmp_path / ".vale.ini").write_text(
            "[*.md]\n\n# --- generated levels ---\nalex.Rule = NO\nSayLess.Rule = error\n",
        )
        generator.levels_block("warning")
        written = (tmp_path / ".vale.ini").read_text()
        assert "alex.Rule = warning" in written
        assert "SayLess.Rule = warning" in written

    def test_a_rule_taken_out_of_off_reports_again(self, generator, tmp_path):
        """A NO the last run wrote does not outlive its place in OFF."""
        self._styles(generator, tmp_path)
        generator.ROOT = tmp_path
        generator.STYLE = tmp_path / "styles/SayLess"
        (tmp_path / ".vale.ini").write_text("[*.md]\n")
        generator.levels_block("warning")
        generator.OFF = generator.OFF - {"Google.Spelling"}
        generator.levels_block("warning")
        assert "Google.Spelling = warning" in (tmp_path / ".vale.ini").read_text()

    def test_raises_on_a_rule_no_style_holds(self, generator, tmp_path):
        """A name in a set that matches no rule is a typo or a rule gone upstream."""
        self._styles(generator, tmp_path)
        generator.ROOT = tmp_path
        generator.STYLE = tmp_path / "styles/SayLess"
        generator.ERROR = frozenset({"alex.Gone"})
        (tmp_path / ".vale.ini").write_text("[*.md]\n")
        with pytest.raises(SystemExit, match=r"alex\.Gone"):
            generator.levels_block("warning")

    def test_keeps_a_level_for_one_file_to_that_file(self, generator, tmp_path):
        """A level in the section for one file stays in that section."""
        self._styles(generator, tmp_path)
        generator.ROOT = tmp_path
        generator.STYLE = tmp_path / "styles/SayLess"
        generator.ERROR = frozenset({"alex.Rule"})
        generator.SCOPED = {"CLAUDE.md": {"alex.Rule": "NO"}}
        (tmp_path / ".vale.ini").write_text("[*.md]\n")
        generator.levels_block("warning")
        written = (tmp_path / ".vale.ini").read_text()
        assert written.split("[CLAUDE.md]")[0].count("alex.Rule = error") == 1
        assert written.split("[CLAUDE.md]")[1].strip() == "alex.Rule = NO"

    def test_switches_off_a_rule_in_off(self, generator, tmp_path):
        """A rule the house rules against is written as NO."""
        self._styles(generator, tmp_path)
        generator.ROOT = tmp_path
        generator.STYLE = tmp_path / "styles/SayLess"
        (tmp_path / ".vale.ini").write_text("[*.md]\n")
        generator.levels_block("warning")
        assert "Google.Spelling = NO" in (tmp_path / ".vale.ini").read_text()

    def test_raises_where_a_style_is_missing(self, generator, tmp_path):
        """An unsynced clone stops rather than writing an empty block."""
        (tmp_path / "styles/SayLess").mkdir(parents=True)
        generator.ROOT = tmp_path
        generator.STYLE = tmp_path / "styles/SayLess"
        (tmp_path / ".vale.ini").write_text("[*.md]\n")
        with pytest.raises(SystemExit, match="vendored styles are missing"):
            generator.levels_block("warning")


@pytest.mark.skipif(shutil.which("vale") is None, reason="needs vale")
@pytest.mark.parametrize(
    ("text", "rule"),
    [
        ("Hint: run it.", "SayLess.SetPhrases"),
        ("Full stop.", "SayLess.SetPhrases"),
        ("Here's the thing: it runs.", "SayLess.SetPhrases"),
        ("The creation of tables runs first.", "SayLess.PlainLanguage"),
        ("The job modified it.", "SayLess.PlainLanguage"),
        ("Both methodologies run.", "SayLess.PlainLanguage"),
        ("The rows were analyzed.", "SayLess.BritishSpelling"),
    ],
)
def test_the_generated_rules_fire_in_vale(tmp_path, text, rule):
    """Each phrase the checker cuts, Vale reports too."""
    page = tmp_path / "page.md"
    page.write_text(text + "\n")
    done = subprocess.run(
        [
            shutil.which("vale"),
            f"--config={SCRIPT.parent / '.vale.ini'}",
            "--output=line",
            page.name,
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert rule in done.stdout
