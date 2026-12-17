"""Tests for the prose checker's exclusion rules.

The patterns come from the skill's reference files, so these cover the logic
that decides what counts as a hit rather than the contents of those lists.
"""

import sys
from pathlib import Path

import check_prose
import pytest
from check_prose import (
    PLACEHOLDER,
    _parse_bullets,
    _parse_tables,
    check,
    check_file,
    drop_skipped_sections,
    load_patterns,
    main,
    python_prose,
)


class TestCheck:
    """Hits and the things that must not become hits."""

    def setup_method(self) -> None:
        """Load the patterns once per test."""
        self.patterns = load_patterns()

    def rules(self, text: str) -> set[str]:
        """Return the phrases flagged as certain hits in the text.

        Returns:
            The phrase from each non-contextual hit.

        """
        return {
            phrase
            for _, _, phrase, contextual in check(text, self.patterns)
            if not contextual
        }

    def phrases(self, text: str) -> set[str]:
        """Return every phrase flagged in the text, whichever tier it sits in.

        Returns:
            The phrase from each hit.

        """
        return {phrase for _, _, phrase, _ in check(text, self.patterns)}

    def test_flags_a_banned_adverb(self) -> None:
        """A banned adverb in plain prose is a hit."""
        assert "just" in self.rules("The job just writes the table.")

    def test_flags_an_em_dash(self) -> None:
        """An em dash is a hit wherever it appears in prose."""
        assert "—" in self.rules("The run failed — the token expired.")

    def test_ignores_a_fenced_code_block(self) -> None:
        """Code fences hold code, so their contents are never prose."""
        assert self.rules("```\nx = 'just a value'\n```") == set()

    def test_ignores_a_tilde_fence(self) -> None:
        """A tilde fence holds code, as a backtick fence does."""
        assert self.rules("~~~\nx = 'just a value'\n~~~") == set()

    def test_a_shorter_fence_inside_a_longer_one_closes_nothing(self) -> None:
        """A fence closes on its own character, at least as many times over."""
        text = "````\n```\nx = 'just a value'\n```\n````\nThe job just ran."
        assert [(n, p) for n, _, p, _ in check(text, self.patterns)] == [(6, "just")]

    def test_a_fence_of_the_other_character_closes_nothing(self) -> None:
        """A tilde line inside a backtick fence is code."""
        assert self.rules("```\n~~~\nx = 'just a value'\n~~~\n```") == set()

    def test_an_open_fence_runs_to_the_end(self) -> None:
        """A fence that never closes holds the rest of the text, as CommonMark reads it."""
        assert self.rules("The job ran.\n\n```\nThe job just ran.\n") == set()

    def test_counts_lines_as_commonmark_does(self) -> None:
        """A form feed or a line separator is no line break, so later lines keep their number."""
        assert [
            n for n, *_ in check("a\fb\u2028c\nThe job just ran.\n", self.patterns)
        ] == [2]
        assert [n for n, *_ in check("a\rThe job just ran.\n", self.patterns)] == [2]

    def test_a_line_with_backticks_after_the_fence_opens_nothing(self) -> None:
        """A backtick fence takes no backtick after it, so this is inline code."""
        assert "just" in self.rules("```foo``` then run it.\n\nThe job just ran.")

    def test_ignores_an_inline_code_span(self) -> None:
        """A backticked identifier keeps its own spelling."""
        assert self.rules("The `color: red;` rule stays as written.") == set()

    def test_ignores_a_double_backtick_span(self) -> None:
        """A span opened by two backticks closes on two, so ``a — b`` is code."""
        assert self.rules("Run ``a — b`` now.") == set()

    def test_ignores_an_indented_code_block(self) -> None:
        """Four spaces after a blank line open a code block."""
        assert self.rules("Run this:\n\n    x = basically()\n\nDone.") == set()

    def test_reads_an_indented_line_under_a_list_item(self) -> None:
        """Under a list item the indent continues the item, so it is prose."""
        assert "just" in self.rules("- Step one.\n\n    The job just ran.")

    def test_ignores_a_quoted_example(self) -> None:
        """Prose that quotes a banned phrase is discussing it, not using it."""
        assert self.rules('Cut "it\'s worth noting" from the draft.') == set()

    def test_allows_catalog(self) -> None:
        """A product name such as Unity Catalog keeps its American spelling."""
        assert self.rules("The bundle writes to its own catalog.") == set()

    def test_matches_whole_words_only(self) -> None:
        """A banned word must not fire inside a longer word."""
        assert self.rules("The implementation steps live in the diff.") == set()

    def test_respects_capitalisation_of_set_phrases(self) -> None:
        """Capitalised, the phrase is a flourish; lowercase, it is punctuation."""
        assert self.rules("Use a comma or a full stop.") == set()
        assert "Full stop." in self.rules("The job fails. Full stop.")

    def test_flags_an_intensifier(self) -> None:
        """An intensifier carries no fact, so it is a certain hit."""
        assert "very" in self.rules("The join is very slow.")

    def test_marks_a_qualified_phrase_as_context_dependent(self) -> None:
        """A parenthetical naming the banned context narrows the ban to it."""
        text = "The run might fail."
        assert "might" not in self.rules(text)
        assert "might" in self.phrases(text)

    def test_marks_context_dependent_words_separately(self) -> None:
        """A word with legitimate uses is reported, but not as a certain hit."""
        text = "Describe how the job works now."
        assert self.rules(text) == set()
        assert any(phrase == "now" for _, _, phrase, _ in check(text, self.patterns))

    def test_allows_rather_than(self) -> None:
        """A comparison reads the same as the intensifier, and is not banned."""
        assert "rather" not in self.phrases("Stack it rather than growing the PR.")
        assert "rather" in self.phrases("The job is rather slow.")

    def test_flags_inflected_spellings(self) -> None:
        """A misspelling reaches the page inflected more often than in the base form."""
        assert "optimize" in self.rules("The job optimized the query.")
        assert "behavior" in self.rules("Both behaviors were analyzed.")

    def test_flags_inflected_long_words(self) -> None:
        """A long word takes its verb and plural endings, a final y included."""
        assert "modify" in self.rules("The job modified the rows.")
        assert "methodology" in self.rules("Both methodologies hold.")
        assert self.rules("The implementation holds.") == set()

    def test_leaves_an_inflected_entry_whole(self) -> None:
        """An entry already inflected takes no endings of its own."""
        assert "canceled" in self.rules("The run was canceled.")
        modeling = next(p for p in self.patterns if p.phrase == "modeling")
        assert "ation" not in modeling.regex.pattern

    def test_flags_every_en_dash(self) -> None:
        """A range takes "to", so an en dash is a fault wherever it sits."""
        assert "\u2013" in self.rules("The run passes \u2013 and lands.")
        assert "\u2013" in self.rules("It takes 2\u20133 runs.")

    def test_keeps_british_inflections(self) -> None:
        """Inflecting the American stem must not catch the British form."""
        assert self.rules("The maths in the dialogue programme checks out.") == set()

    def test_skips_a_row_that_keeps_the_word(self) -> None:
        """A row offering the word as an alternative is not asking for a swap."""
        assert self.rules("The request sat in jail for an hour.") == set()

    def test_keeps_a_rationale_qualifier_certain(self) -> None:
        """A parenthetical giving the reason does not narrow the ban."""
        assert "This matters because" in self.rules("This matters because it fails.")
        assert "could potentially" in self.rules("The run could potentially fail.")

    def test_reports_a_phrase_listed_twice_once(self) -> None:
        """A phrase in two reference files must not report twice, or in both tiers."""
        hits = check("Moving forward we ship it.", self.patterns)
        assert [h for h in hits if h[2] == "moving forward"] == [
            (1, "Long word", "moving forward", False),
        ]

    def test_finds_a_phrase_split_over_a_wrap(self) -> None:
        """Hard-wrapped prose still breaks the phrase rules it straddles."""
        hits = check("We ship it at the end of\nthe day regardless.", self.patterns)
        assert (1, "Filler phrases", "at the end of the day", False) in hits
        assert len(hits) == 1

    def test_ignores_a_phrase_split_over_a_paragraph(self) -> None:
        """A blank line ends the sentence, so the phrase does not straddle it."""
        assert self.rules("We ship it at the end of\n\nthe day regardless.") == set()

    def test_matches_a_bare_table_placeholder(self) -> None:
        """The tables write a placeholder as a bare X, the bullets as [X]."""
        assert "the implementation of X" in self.rules("the implementation of the map")

    def test_finds_a_phrase_split_over_an_indented_wrap(self) -> None:
        """A wrapped bullet indents its continuation, which is not a word break."""
        text = "- We ship it at the end of\n  the day regardless."
        assert (1, "Filler phrases", "at the end of the day", False) in check(
            text, self.patterns
        )

    def test_masks_a_quotation_split_over_a_wrap(self) -> None:
        """A quotation that wraps is still the writer discussing the phrase."""
        assert check('He said "at the end of\nthe day" here.', self.patterns) == []

    def test_flags_a_dash_inside_a_quotation(self) -> None:
        """A dash lands on the page whether quoted or not."""
        assert "—" in self.rules('He said "the run failed — again" here.')

    def test_an_inch_mark_opens_no_quotation(self) -> None:
        """A quote mark after a digit closes nothing, so the prose after it stays."""
        text = 'A 12" pipe. The job just failed — again, said "someone".'
        assert {"just", "—"} <= self.rules(text)

    def test_a_quote_inside_a_word_opens_no_quotation(self) -> None:
        """Only a quote mark at the edge of a word opens or closes a quotation."""
        assert "just" in self.rules('The x"y field just broke "here".')

    @pytest.mark.parametrize(
        "text",
        [
            'Never write *"just"* here.',
            '| "just" | x |',
            '|"just"|',
            'key:"just"',
            'The "just"\'s tone.',
            '("just")',
            "Cut \u201cjust\u201d from it.",
        ],
    )
    def test_names_a_word_in_quotes_beside_punctuation(self, text: str) -> None:
        """Punctuation round a quotation leaves it a quotation."""
        assert "just" not in self.rules(text)

    def test_a_long_quotation_is_prose(self) -> None:
        """A quotation past six words is a passage, not a word being named."""
        assert "just" in self.rules(
            'He wrote "we just shipped the whole thing on time".'
        )

    def test_flags_a_possessive_on_an_inanimate_owner(self) -> None:
        """An inanimate owner takes of, to, for or in, never the possessive."""
        assert (1, "Possessive", "job's", True) in check(
            "The job's failure reason lands on the table.", self.patterns
        )

    def test_allows_a_possessive_on_a_person(self) -> None:
        """People and teams keep the possessive."""
        assert self.phrases("The team's decision stands.") == set()

    def test_allows_a_contraction(self) -> None:
        """An 's standing in for "is" is not a possessive."""
        assert self.phrases("It's the column that carries the join.") == set()

    def test_ignores_a_possessive_in_a_quoted_example(self) -> None:
        """The mask covers the possessive heuristic, as it covers the word lists."""
        assert self.phrases('Write it as "the job\'s reason" nowhere.') == set()

    def test_flags_an_inanimate_subject_taking_a_minded_verb(self) -> None:
        """A session cannot search, so the subject in front of the verb is wrong."""
        text = "A session that searched several regions counts once."
        assert "A session that searched" in self.phrases(text)

    def test_allows_a_person_taking_a_minded_verb(self) -> None:
        """People and teams do hold intentions."""
        assert self.phrases("The team agreed the shape.") == set()

    def test_allows_a_verb_an_inanimate_subject_takes(self) -> None:
        """A job running is idiomatic, not false agency."""
        assert self.phrases("The job runs nightly.") == set()

    def test_flags_an_artefact_handed_an_action(self) -> None:
        """A report is read, so it prints nothing."""
        assert "The report prints" in self.rules("The report prints one place.")

    def test_flags_an_artefact_behind_a_modifier(self) -> None:
        """A word between the determiner and the artefact hides nothing."""
        text = "The KPI set the PDF report presents."
        assert "the PDF report presents" in self.rules(text)

    def test_flags_an_artefact_acting_inside_a_relative_clause(self) -> None:
        """Moving the artefact behind the noun leaves it the subject."""
        text = "The accounts the request names sent the event."
        assert "The accounts the request names" in self.rules(text)

    def test_flags_a_past_tense_the_noun_reading_cannot_claim(self) -> None:
        """A past tense reads one way, so a form of be after it changes nothing."""
        text = "An account the request named is on the table."
        assert "An account the request named" in self.rules(text)

    def test_allows_the_same_word_read_as_a_noun(self) -> None:
        """A preposition after the word settles it as a plural noun."""
        assert self.phrases("The file names in the volume stay.") == set()

    def test_allows_a_document_holding_a_fact(self) -> None:
        """A doc holding a fact is the exception the project style keeps."""
        assert self.phrases("Only what this file knows.") == set()

    def test_every_pattern_matches_the_phrase_it_came_from(self) -> None:
        """An entry the reference lists but the regex cannot meet is dead."""
        dead = [
            p.phrase
            for p in self.patterns
            if not p.regex.search(PLACEHOLDER.sub("word", p.phrase.replace("[X]", "X")))
        ]
        assert dead == []

    @pytest.mark.parametrize(
        "text",
        [
            "Let me walk you through the setup.",
            "In this section, we'll cover it.",
            "But that's another PR for later.",
        ],
    )
    def test_matches_an_entry_that_runs_on(self, text: str) -> None:
        """An entry ending in an ellipsis matches whatever follows it."""
        assert self.rules(text)

    def test_matches_a_typographic_apostrophe(self) -> None:
        """Pasted text carries the curly apostrophe the reference does not."""
        assert self.rules("Here\u2019s the thing: it fails.") == {"Here's the thing:"}

    def test_skips_a_section_that_catalogues_the_rules(self) -> None:
        """A section listing the banned strings is not using them."""
        text = "## The rules a checker cannot read\n\nNo hedges: perhaps."
        assert self.rules(drop_skipped_sections(text)) == set()

    def test_checks_a_skipped_heading_outside_the_plugin(self) -> None:
        """A reply or a user doc with the same heading still gets every check."""
        assert check("## Idioms\nA reply \u2014 dash\n", []) != []

    def test_skips_the_section_in_a_file_of_the_plugin(self, tmp_path: Path) -> None:
        """Only the plugin's own docs catalogue the rules under these headings."""
        text = "## Idioms\n\nA line \u2014 dash.\n"
        manifest = tmp_path / "1a2b/.claude-plugin/plugin.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text('{"name": "say-less"}')
        own = tmp_path / "1a2b/skills/SKILL.md"
        own.parent.mkdir()
        own.write_text(text)
        user = tmp_path / "doc.md"
        user.write_text(text)
        assert check_file(own, []) == []
        assert check_file(user, []) != []

    def test_knows_its_own_files(self) -> None:
        """The checker sits in the plugin, so its manifest marks the file."""
        assert check_prose.ours(Path(check_prose.__file__))

    def test_checks_a_user_folder_named_after_the_plugin(self, tmp_path: Path) -> None:
        """Only the plugin manifest marks a file as the plugin's own."""
        user = tmp_path / "say-less/guide.md"
        user.parent.mkdir()
        user.write_text("## Idioms\n\nA line \u2014 dash.\n")
        assert check_file(user, []) != []

    def test_skips_a_reference_in_any_copy(self, tmp_path: Path) -> None:
        """A checkout of the repo holds the same catalogue as the installed copy."""
        reference = tmp_path / "skills/prose/references/banned-phrases.md"
        reference.parent.mkdir(parents=True)
        reference.write_text("- just\n")
        assert check_file(reference, self.patterns) is None

    def test_a_comment_in_a_fence_ends_no_skipped_section(self) -> None:
        """A shell comment inside a fence is code, not a heading."""
        text = "## Idioms\n\n```bash\n# install\n```\n\nmove the needle"
        assert self.phrases(drop_skipped_sections(text)) == set()

    def test_a_hashtag_is_no_heading(self) -> None:
        """A heading takes a space after its hashes."""
        text = drop_skipped_sections("## Idioms\n\n#tag\nmove the needle")
        assert self.phrases(text) == set()

    def test_reports_no_source_as_a_failure(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """A mistyped command must not print a clean report."""
        monkeypatch.setattr(sys, "argv", ["check_prose.py"])
        with pytest.raises(SystemExit) as stopped:
            main()
        assert stopped.value.code == 2
        assert "0 hits" not in capsys.readouterr().out


class TestPythonProse:
    """What of a Python file reaches the checker."""

    def setup_method(self) -> None:
        """Load the patterns once per test."""
        self.patterns = load_patterns()

    def phrases(self, source: str) -> set[str]:
        """Return every phrase flagged in the prose of a Python source.

        Returns:
            The phrase from each hit, whichever tier it sits in.

        """
        return {
            phrase for _, _, phrase, _ in check(python_prose(source), self.patterns)
        }

    def test_ignores_code(self) -> None:
        """Identifiers are code, so `None`, `math` and `now()` are not hits."""
        source = "import math\nx = None\nts = pd.Timestamp.now()\n"
        assert self.phrases(source) == set()

    def test_keeps_a_docstring(self) -> None:
        """A docstring is prose and reports on its own line."""
        source = 'def f():\n    """Just a stub."""\n    return None\n'
        hits = check(python_prose(source), self.patterns)
        assert [(line, phrase) for line, _, phrase, _ in hits] == [(2, "just")]

    def test_keeps_a_comment(self) -> None:
        """A comment is prose and the code beside it is not."""
        source = "x = None  # just the default\n"
        assert self.phrases(source) == {"just"}

    def test_keeps_a_docstring_and_drops_the_code_beside_it(self) -> None:
        """Code sharing a line with a docstring is still code."""
        source = 'def f(x=None):\n    """Just a stub."""; y = None\n'
        assert self.phrases(source) == {"just"}

    def test_keeps_a_comment_beside_a_docstring(self) -> None:
        """A comment on a docstring line adds to the prose, never replaces it."""
        source = 'def f():\n    """Just a stub."""  # very short\n'
        assert self.phrases(source) == {"just", "very"}

    def test_joins_a_comment_wrapped_over_two_lines(self) -> None:
        """A phrase split across comment lines is still one phrase."""
        source = "def f():\n    # we could\n    # potentially do it\n    pass\n"
        assert "could potentially" in self.phrases(source)

    def test_keeps_a_string_literal(self) -> None:
        """A column comment in the requests-table DDL is prose to check."""
        source = "DDL = '''id STRING COMMENT 'the request named it' '''\n"
        assert self.phrases(source) == {"the request named"}

    def test_keeps_a_double_quoted_string(self) -> None:
        """Most Python quotes with double quotes, so those strings are prose too."""
        assert self.phrases('x = "we just ran it"\n') == {"just"}
        assert self.phrases('x = f"we just ran {n}"\n') == {"just"}

    def test_drops_a_string_without_a_space(self) -> None:
        """A dict key or an API field name is code the writer cannot rename."""
        assert self.phrases('x = {"color": 1}\n') == set()

    def test_keeps_a_docstring_inside_a_function(self) -> None:
        """An indent after a blank line is not a code block in Python prose."""
        source = 'def f():\n    x = 1\n\n    """Just a stub."""\n'
        assert self.phrases(source) == {"just"}

    def test_keeps_the_comments_of_unparseable_source(self) -> None:
        """A syntax error keeps the comments and drops the code and strings."""
        source = "def (\n# just here\ncolorize('color')\n"
        assert self.phrases(source) == {"just"}

    def test_a_double_hash_comment_is_no_heading(self) -> None:
        """A `## Idioms` comment skips no section, so later lines still report."""
        source = 'x = 1  ## Idioms\ny = "we just ran it"\n'
        assert self.phrases(source) == {"just"}


class TestParseTables:
    """Reading the reference tables, including rows nobody meant to write."""

    def test_skips_a_cell_holding_only_a_qualifier(self, tmp_path: Path) -> None:
        """A malformed row is skipped, so one bad cell cannot stop the run."""
        table = tmp_path / "swaps.md"
        table.write_text(
            "## Swaps\n\n| Avoid | Use |\n| --- | --- |\n"
            "| (delete) | x |\n| utilise | use |\n",
        )
        assert [p.phrase for p in _parse_tables(table, "Long word")] == ["utilise"]

    def test_reads_a_comment_in_a_fence_as_code(self, tmp_path: Path) -> None:
        """A `# comment` in a fence opens no section, so a skipped one stays skipped."""
        reference = tmp_path / "phrases.md"
        reference.write_text(
            "## Cuts\n\n- delve\n\n## When to add to this list\n\n"
            "```sh\n# a comment\n```\n\n- tapestry\n",
        )
        assert [p.phrase for p in _parse_bullets(reference)] == ["delve"]


def test_keeps_a_cased_phrase_beside_the_same_word(tmp_path: Path, monkeypatch) -> None:
    """A cased set phrase and an uncased word in the same letters both report."""
    (tmp_path / "banned-phrases.md").write_text('## Cuts\n\n- "Period."\n- period.\n')
    (tmp_path / "british-english.md").write_text("")
    (tmp_path / "plain-language.md").write_text("")
    monkeypatch.setattr(check_prose, "REFERENCES", tmp_path)
    assert sorted((p.phrase, p.cased) for p in load_patterns()) == [
        ("Period.", True),
        ("period.", False),
    ]
