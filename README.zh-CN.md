![copy-lint: 逐行找出中英文草稿里的套话](assets/banner.png)

# copy-lint

[English](README.md) | 简体中文

[![License: Apache-2.0 and MIT](https://img.shields.io/badge/license-Apache--2.0%20%2B%20MIT-blue.svg)](NOTICE) ![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg) ![No dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)

**找出中英文草稿里的套话。一分钟内告诉你在第几行、第几列，以及怎么改。**

适合发帖、回消息之前想先过一遍的写作者和开发者。

![一段两行的草稿，四处套话被划出，copy-lint 的输出逐条指出位置并给出改法](assets/before-after.png)

它只标出行号、列号和改法，不动你的原稿。下面是在 [`examples/two-lines.md`](examples/two-lines.md) 上的完整输出，比图里多一条提示：

```text
$ copy-lint --mode reply examples/two-lines.md
examples/two-lines.md:1:1: warn stock-opener "Great question" | Stock opener that praises or thanks first. Fix: Start with the point
examples/two-lines.md:1:17: warn binary-contrast "it's not just a tool, it's a" | Binary contrast ("not X, it's Y"). Fix: State Y directly
examples/two-lines.md:1:26: hint empty-adverb "just" | Often-empty adverb. Fix: Cut it unless it carries emphasis or the writer's rhythm
examples/two-lines.md:2:1: warn zh-bottom-line-opener "说白了" | 「说白了」式开头. Fix: 直接说那句话
examples/two-lines.md:2:5: warn zh-colon-reveal "关键在于：" | 冒号揭晓（「关键在于：……」）. Fix: 直接把那句话说出来
5 finding(s), 4 failing
```

## 快速上手

需要 Python 3.8 及以上。`copy-lint` 只用标准库，没有第三方依赖。

```bash
git clone https://github.com/ipsion-labs/copy-lint
cd copy-lint
python3 -m venv .venv && . .venv/bin/activate
pip install .            # 在本仓库的克隆里安装，无依赖
copy-lint --list-rules
```

检查示例草稿：

```bash
copy-lint examples/draft.md
```

第一条结果长这样。`1:1` 表示第 1 行第 1 列。

```text
examples/draft.md:1:1: warn stock-opener "Great question" | Stock opener that praises or thanks first. Fix: Start with the point
```

从标准输入（`-`）检查一条短回复：

```bash
echo '说白了，关键在于：先跑起来。' | copy-lint --mode reply -
```

> [!TIP]
> Ipsion 的智能体在每份草稿发出去之前，都会先跑一遍 copy-lint。
> [在 ipsion.ai 上看它怎么用](https://ipsion.ai/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint&utm_content=readme-zh)。

## 检查什么

- **英文草稿：** 被滥用的流行词、套路开头、「不是 X 而是 Y」式对比、冒号揭晓、总结式结尾、反复出现的破折号。
- **中文草稿（去 AI 味）：** 「说白了」式开头、「不是……是……」对比、用顿号串起的长列表，以及其他常见套路。
- **短回复：** 针对短文案的更严规则，比如不用破折号。中文回复限 90 字，并提示至少带一个语气词。

命中一条，只说明这一行值得再读一遍，并不能判断是谁写的。符合你自己语气的写法就留着，用不上的规则可以关掉。

## 命令行选项

| 选项 | 用途 |
|---|---|
| `--mode auto\|post\|reply` | 选择模式。`auto` 会把少于 120 个英文单词或 150 个汉字的文本当作短文案；`reply` 直接套用短文案规则。 |
| `--json` | 以 JSON 输出结果，按文件分组。 |
| `--disable rule-a,rule-b` | 跳过指定规则。 |
| `--strict` | 提示（hint）也算不通过。 |
| `--list-rules` | 列出全部规则。 |

退出码可以接进 CI、pre-commit 钩子或发送按钮：默认 `0` 表示没有问题，`1` 表示至少有一条警告，`2` 表示输入有误。加上 `--strict` 后，提示也会让结果不通过。

在终端里跑出干净结果时，copy-lint 会多打印一行，请你在 GitHub 上点个星。在 CI、管道或 `--json` 模式下不会出现；设置 `COPY_LINT_NO_STAR=1` 可以关掉它。

## 在 Python 里调用

```python
from copy_lint import lint
for f in lint("Here's the thing: it works."):
    print(f["rule"], f["line"], f["col"], f["fix"])
```

## 致谢与许可

英文规则基于 **Peter Yang** 的写作编辑指南 [no-ai-slop](https://github.com/petergyang/no-ai-slop)（MIT）。本项目把其中的模式清单变成了可以直接运行的检查。中文规则、短回复规则和检查引擎是新写的。

- **MIT：** Peter Yang 的模式清单和英文词表原样保留在 `upstream/no-ai-slop/`，许可见 `LICENSE-MIT`。`src/copy_lint/rules_en.py` 同样采用 MIT。
- **Apache-2.0：** 其余部分均由 Ipsion Labs 编写，见 `LICENSE`。`NOTICE` 里写明了各部分归属。

## 用上完整的系统

copy-lint 只标出套话、给出改法，不会替你改稿。
Ipsion 可以直接用：它的智能体会按你的语气起草、检查、改写，只有你点头才会发出。
[在 ipsion.ai 上试试](https://ipsion.ai/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint&utm_content=readme-zh)。

更多：[Ipsion Labs 全部工具](https://ipsion.ai/labs/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint&utm_content=readme-zh) · [帮助中心](https://ipsion.ai/help/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint&utm_content=readme-zh) · [每周直播共建](https://ipsion.ai/weekly/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint&utm_content=readme-zh) · [博客](https://ipsion.ai/blog/?utm_source=github&utm_medium=oss&utm_campaign=copy-lint&utm_content=readme-zh)
