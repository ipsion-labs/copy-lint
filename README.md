![copy-lint: find stock phrases in English and Chinese drafts, line by line](assets/banner.png)

# copy-lint

English | [简体中文](README.zh-CN.md)

[![License: Apache-2.0 and MIT](https://img.shields.io/badge/license-Apache--2.0%20%2B%20MIT-blue.svg)](NOTICE) ![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg) ![No dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)

**Find stock phrases in English and Chinese drafts. Get the line, column, and a suggested fix in under a minute.**

For writers and developers who want an editing check before they publish a post or send a reply.

![A two-line draft with four stock phrases underlined, and copy-lint's output pointing at each one with a fix](assets/before-after.png)

It points at the line and column and says what to do. Your draft stays as you wrote it. The full run on [`examples/two-lines.md`](examples/two-lines.md), including one hint the picture leaves out:

```text
$ copy-lint --mode reply examples/two-lines.md
examples/two-lines.md:1:1: warn stock-opener "Great question" | Stock opener that praises or thanks first. Fix: Start with the point
examples/two-lines.md:1:17: warn binary-contrast "it's not just a tool, it's a" | Binary contrast ("not X, it's Y"). Fix: State Y directly
examples/two-lines.md:1:26: hint empty-adverb "just" | Often-empty adverb. Fix: Cut it unless it carries emphasis or the writer's rhythm
examples/two-lines.md:2:1: warn zh-bottom-line-opener "说白了" | 「说白了」式开头. Fix: 直接说那句话
examples/two-lines.md:2:5: warn zh-colon-reveal "关键在于：" | 冒号揭晓（「关键在于：……」）. Fix: 直接把那句话说出来
5 finding(s), 4 failing
```

## Quick start

You need Python 3.8+. `copy-lint` uses only the standard library.

```bash
git clone https://github.com/ipsion-labs/copy-lint
cd copy-lint
python3 -m venv .venv && . .venv/bin/activate
pip install .            # from a clone of this repo; no dependencies
copy-lint --list-rules
```

Check the example draft.

```bash
copy-lint examples/draft.md
```

The first finding looks like this. `1:1` means line 1, column 1.

```text
examples/draft.md:1:1: warn stock-opener "Great question" | Stock opener that praises or thanks first. Fix: Start with the point
```

Check a short reply from standard input (`-`).

```bash
echo '说白了，关键在于：先跑起来。' | copy-lint --mode reply -
```

> [!TIP]
> copy-lint is the check Ipsion's agents run before any draft goes out.
> [See it run on ipsion.ai](https://ipsion.ai/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint).

## What it checks

- **English drafts:** banned buzzwords, stock openers, binary contrasts, colon reveals, summary endings, and repeated em dashes.
- **Chinese drafts (去 AI 味):** 「说白了」 openers, 「不是……是……」 contrasts, long lists joined with `、`, and other stock patterns.
- **Short replies:** tighter rules for short copy, including no em dashes. Chinese replies have a 90-character cap and a hint to include at least one 语气词.

A match is a reason to reread a line. It cannot tell you who wrote it. Keep wording that fits your voice and disable rules that don’t.

## CLI options

| Option | Use |
|---|---|
| `--mode auto\|post\|reply` | Choose a mode. `auto` treats text under 120 English words or 150 Chinese characters as short. `reply` applies the short-copy rules. |
| `--json` | Get findings as JSON, keyed by file. |
| `--disable rule-a,rule-b` | Skip the named rules. |
| `--strict` | Make hints fail the run too. |
| `--list-rules` | List the rules. |

Use the exit code in CI, a pre-commit hook, or a send button. By default, `0` means clean, `1` means at least one warning, and `2` means bad input. With `--strict`, hints also return a failing result.

After a clean run in a terminal, copy-lint prints one line asking for a GitHub star. It never prints in CI, in a pipe, or with `--json`. Set `COPY_LINT_NO_STAR=1` to turn it off.

## Use from Python

```python
from copy_lint import lint
for f in lint("Here's the thing: it works."):
    print(f["rule"], f["line"], f["col"], f["fix"])
```

## Credits and license

The English rules are based on [no-ai-slop](https://github.com/petergyang/no-ai-slop), the editing guide by **Peter Yang** (MIT). This package turns its pattern catalog into runnable checks. The Chinese rules, short-reply rules, and lint engine are new.

- **MIT:** Peter Yang’s pattern catalog and English word lists are kept unchanged in `upstream/no-ai-slop/`, with his license in `LICENSE-MIT`. `src/copy_lint/rules_en.py` is also MIT.
- **Apache-2.0:** Everything else is by Ipsion Labs. See `LICENSE`. `NOTICE` lists which parts are whose.

## Use the whole system

copy-lint flags phrases and suggests fixes. It does not rewrite your draft.
Ipsion is ready to use: its agents draft, check and rewrite in your voice, and send only with your OK.
[Try it on ipsion.ai](https://ipsion.ai/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint).

Learn more: [All Ipsion Labs tools](https://ipsion.ai/labs/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint) · [Help center](https://ipsion.ai/help/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint) · [Weekly live build sessions](https://ipsion.ai/weekly/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint) · [Blog](https://ipsion.ai/blog/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint)
