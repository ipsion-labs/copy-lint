# copy-lint

A linter for drafts. It flags the patterns that make writing read as machine-made, in English and Chinese (去 AI 味): banned buzzwords, "it's not X, it's Y", colon reveals, throat-clearing openers, summary endings, em-dash habits, 「说白了」 openers, 「不是……是……」, long 、 lists and more. It points at the line and says what to do. It does not rewrite your text.

The English rules are built on [no-ai-slop](https://github.com/petergyang/no-ai-slop) by **Peter Yang** (MIT). His skill is the editing guide; this package turns its pattern catalog into checks you can run in CI, a pre-commit hook or a send button. The Chinese rules, the short-reply rules and the engine are new.

## Install (60 seconds)

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install .            # from a clone of this repo; no dependencies
copy-lint --list-rules
```

Python 3.8+. Standard library only.

## Example

```bash
$ copy-lint examples/draft.md
examples/draft.md:1:1: warn stock-opener "Great question" | Stock opener that praises or thanks first. Fix: Start with the point
examples/draft.md:1:46: warn binary-contrast "it's not just a tool, it's a" | Binary contrast ("not X, it's Y"). Fix: State Y directly
examples/draft.md:3:1: warn colon-reveal "Here's the thing: m" | Colon reveal ("The best part: it learns"). Fix: Say it as one plain sentence
examples/draft.md:5:1: warn summary-ending "Ultimately," | Summary-recap ending. Fix: End on the last concrete point instead
...
$ echo $?
1
```

```bash
$ echo '说白了，关键在于：先跑起来。' | copy-lint --mode reply -
<stdin>:1:1: warn zh-bottom-line-opener "说白了" | 「说白了」式开头. Fix: 直接说那句话
<stdin>:1:5: warn zh-colon-reveal "关键在于：" | 冒号揭晓（「关键在于：……」）. Fix: 直接把那句话说出来
```

Options:

- `--mode auto|post|reply`: `reply` applies short-copy rules (no em dash at all) and the Chinese reply cap (90 characters, at least one 语气词 as a hint). `auto` treats text under 120 English words or 150 Chinese characters as short.
- `--json`: findings as JSON, keyed by file.
- `--disable rule-a,rule-b`: skip rules.
- `--strict`: hints fail the run too.
- Exit code: `0` clean, `1` at least one warning, `2` bad input.

Use it from Python:

```python
from copy_lint import lint
for f in lint("Here's the thing: it works."):
    print(f["rule"], f["line"], f["col"], f["fix"])
```

## Self-host vs Ipsion

| | copy-lint (this repo) | Ipsion |
|---|---|---|
| What you get | The checks, on your machine | An agent team that drafts, lints, rewrites and sends for you |
| Rewrites | No, it points at lines | Yes, in your voice, on your OK |
| Languages | English, Chinese | English, Chinese |
| Cost | Free, Apache-2.0 / MIT | Paid plans |
| Start | `pip install .` | [ipsion.ai/join](https://ipsion.ai/join/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint) |

## Credits and license

- Pattern catalog and English word lists: Peter Yang, [no-ai-slop](https://github.com/petergyang/no-ai-slop), MIT. His files are kept unchanged in `upstream/no-ai-slop/` with his license in `LICENSE-MIT`. `src/copy_lint/rules_en.py` is MIT.
- Everything else: Ipsion Labs, Apache-2.0 (`LICENSE`). `NOTICE` lists which parts are whose.

A linter catches the shape of a pattern, not intent. Treat a finding as a prompt to reread the line; `--disable` what does not fit your voice.
