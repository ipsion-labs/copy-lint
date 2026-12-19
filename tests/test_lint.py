# SPDX-License-Identifier: Apache-2.0
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

try:  # the installed package (pip install .)
    from copy_lint import lint, main, all_rules
except ImportError:  # a plain checkout
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
    from copy_lint import lint, main, all_rules

HERE = os.path.dirname(__file__)
EXAMPLES = os.path.join(HERE, "..", "examples")


def rules(text, **kw):
    return {f["rule"] for f in lint(text, **kw)}


def warns(text, **kw):
    return [f for f in lint(text, **kw) if f["severity"] == "warn"]


class EnglishRules(unittest.TestCase):
    def test_banned_word_inflections(self):
        self.assertIn("banned-word", rules("We leveraged the data to delve into it."))

    def test_binary_contrast(self):
        self.assertIn("binary-contrast", rules("It's not a bug, it's a feature."))
        self.assertIn("binary-contrast", rules("This isn't luck. It's practice."))

    def test_binary_contrast_needs_a_negation(self):
        self.assertNotIn("binary-contrast", rules("It was late, it was cold, and we went home."))

    def test_colon_reveal_is_case_sensitive(self):
        self.assertIn("colon-reveal", rules("The best part: it learns."))
        self.assertNotIn("colon-reveal", rules("The agenda: Monday standup."))

    def test_throat_clearing_and_faux_insight(self):
        got = rules("Here's the thing. What most people get wrong is timing.")
        self.assertTrue({"throat-clearing", "faux-insight"} <= got)

    def test_rhetorical_setup_with_punctuation(self):
        self.assertIn("rhetorical-setup", rules("Plot twist: it worked."))
        self.assertIn("rhetorical-setup", rules("The result? Nobody noticed."))

    def test_summary_ending_reports_its_own_line(self):
        f = [x for x in lint("One line.\n\nUltimately, it shipped.") if x["rule"] == "summary-ending"]
        self.assertEqual(f[0]["line"], 3)

    def test_stock_opener(self):
        self.assertIn("stock-opener", rules("Great question! The answer is 4."))

    def test_curly_apostrophe(self):
        self.assertIn("throat-clearing", rules("Here’s the thing."))

    def test_em_dash_short_vs_long(self):
        self.assertIn("em-dash", rules("Ship it — today."))
        long_text = " ".join(["word"] * 200) + " a — b — c."
        self.assertNotIn("em-dash", rules(long_text))
        self.assertIn("em-dash", rules(long_text + " d — e."))

    def test_stacked_fragments(self):
        self.assertIn("stacked-fragments", rules("We tried. It broke. We fixed it. Done."))

    def test_emoji_heading_and_bold(self):
        self.assertIn("emoji-heading", rules("## \U0001F680 Launch notes\n"))
        self.assertIn("decorative-bold", rules("A **b** c **d** e **f** g."))

    def test_adverb_is_only_a_hint(self):
        self.assertEqual(warns("We actually shipped on Tuesday."), [])


class ChineseRules(unittest.TestCase):
    def test_patterns(self):
        got = rules("说白了，关键在于：先跑起来。不是工具的问题，是流程的问题。")
        self.assertTrue({"zh-bottom-line-opener", "zh-colon-reveal", "zh-binary-contrast"} <= got)

    def test_opener_points_at_its_own_line(self):
        f = [x for x in lint("It works.\n说白了，先跑起来。好的。说穿了，就这样。") if x["rule"] == "zh-bottom-line-opener"]
        self.assertEqual([(x["line"], x["col"], x["match"]) for x in f], [(2, 1, "说白了"), (2, 13, "说穿了")])

    def test_openers_and_questions(self):
        self.assertIn("zh-credential-opener", rules("我踩过很多坑，这个要先备份。"))
        self.assertIn("zh-announce-question", rules("想确认一下，你们用的是哪个版本？"))
        self.assertIn("zh-insight-shape", rules("真正的关键是数据。"))

    def test_dash(self):
        self.assertIn("zh-dash", rules("先备份——再升级。"))

    def test_reply_mode_length_and_particle(self):
        long_reply = "这个问题我们之前也遇到过" * 9 + "。"
        got = rules(long_reply, mode="reply")
        self.assertIn("zh-length", got)
        self.assertIn("zh-particle-floor", got)
        self.assertNotIn("zh-length", rules(long_reply, mode="post"))

    def test_list_is_a_hint(self):
        fs = [f for f in lint("我们试了定价、文案、渠道。") if f["rule"] == "zh-long-list"]
        self.assertEqual(fs[0]["severity"], "hint")


class CleanText(unittest.TestCase):
    def test_clean_english(self):
        with open(os.path.join(EXAMPLES, "clean.md"), encoding="utf-8") as fh:
            self.assertEqual(lint(fh.read()), [])

    def test_clean_chinese_reply(self):
        self.assertEqual(lint("这个我们上周也遇到了，导出超过 50MB 会超时，改成分段上传就好了呢。", mode="reply"), [])

    def test_disable(self):
        self.assertNotIn("binary-contrast", rules("It's not a bug, it's a feature.", disable=["binary-contrast"]))

    def test_bad_mode(self):
        with self.assertRaises(ValueError):
            lint("x", mode="tweet")

    def test_rule_ids_unique(self):
        ids = [r[0] for r in all_rules()]
        self.assertEqual(len(ids), len(set(ids)))


class Cli(unittest.TestCase):
    def run_cli(self, argv, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        old = sys.stdin
        sys.stdin = io.StringIO(stdin)
        try:
            with redirect_stdout(out), redirect_stderr(err):
                code = main(argv)
        finally:
            sys.stdin = old
        return code, out.getvalue(), err.getvalue()

    def test_exit_codes(self):
        code, out, _ = self.run_cli([os.path.join(EXAMPLES, "draft.md")])
        self.assertEqual(code, 1)
        self.assertIn("binary-contrast", out)
        code, _, _ = self.run_cli([os.path.join(EXAMPLES, "clean.md")])
        self.assertEqual(code, 0)

    def test_json_from_stdin(self):
        code, out, _ = self.run_cli(["--json", "-"], stdin="It's not a bug, it's a feature.")
        self.assertEqual(code, 1)
        data = json.loads(out)
        self.assertEqual(data["<stdin>"][0]["rule"], "binary-contrast")

    def test_strict_fails_on_hints(self):
        self.assertEqual(self.run_cli(["-"], stdin="We actually shipped on Tuesday.")[0], 0)
        self.assertEqual(self.run_cli(["--strict", "-"], stdin="We actually shipped on Tuesday.")[0], 1)

    def test_unknown_rule_and_missing_file(self):
        self.assertEqual(self.run_cli(["--disable", "nope", "-"], stdin="x")[0], 2)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.run_cli([os.path.join(d, "missing.md")])[0], 2)


class TtyErr(io.StringIO):
    def isatty(self):
        return True


class StarLine(unittest.TestCase):
    def run_tty(self, stdin, env=None):
        err, old_in, old_err = TtyErr(), sys.stdin, sys.stderr
        old_env = os.environ.pop("COPY_LINT_NO_STAR", None)
        if env:
            os.environ["COPY_LINT_NO_STAR"] = env
        sys.stdin, sys.stderr = io.StringIO(stdin), err
        try:
            with redirect_stdout(io.StringIO()):
                code = main(["-"])
        finally:
            sys.stdin, sys.stderr = old_in, old_err
            os.environ.pop("COPY_LINT_NO_STAR", None)
            if old_env is not None:
                os.environ["COPY_LINT_NO_STAR"] = old_env
        return code, err.getvalue()

    def test_clean_run_at_terminal_asks_once(self):
        code, err = self.run_tty("We shipped on Tuesday.")
        self.assertEqual(code, 0)
        self.assertEqual(err.count("github.com/ipsion-labs/copy-lint"), 1)

    def test_no_ask_on_failing_run(self):
        code, err = self.run_tty("It's not a bug, it's a feature.")
        self.assertEqual(code, 1)
        self.assertNotIn("star", err)

    def test_no_ask_when_opted_out_or_piped(self):
        self.assertNotIn("star", self.run_tty("We shipped on Tuesday.", env="1")[1])
        self.assertNotIn("star", Cli.run_cli(Cli(), ["-"], stdin="We shipped on Tuesday.")[2])


if __name__ == "__main__":
    unittest.main()
