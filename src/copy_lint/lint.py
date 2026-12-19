# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Ipsion Labs
"""copy-lint engine and CLI. No dependencies beyond the standard library."""
import argparse
import json
import os
import re
import sys

from . import rules_en, rules_zh

SHORT_WORDS = 120   # English: under this many words counts as short copy
SHORT_CJK = 150     # Chinese: under this many characters counts as short copy
REPLY_CJK_MAX = 90  # Chinese reply hard cap

# Openers that grade or thank before saying anything (Ipsion Labs addition).
OPENER_RULES = [
    ("stock-opener", "warn",
     r"^[ \t]*(?:great question|good question|love this|what a great \w+|thanks for sharing|absolutely[!,.])",
     "Stock opener that praises or thanks first", "Start with the point"),
]
OPENERS_COMPILED = [(rid, sev, re.compile(rx, re.IGNORECASE | re.MULTILINE), msg, fix)
                    for rid, sev, rx, msg, fix in OPENER_RULES]

WHOLE_TEXT_RULES = [
    ("em-dash", "warn", "Em dash used as a rhythm crutch", "None in short copy; at most 2 in long copy"),
    ("stacked-fragments", "warn", "Three or more very short sentences in a row", "Join them into full sentences"),
    ("emoji-heading", "warn", "Emoji in a heading", "Drop the emoji"),
    ("decorative-bold", "hint", "Bold sprinkled through one paragraph", "Keep bold for the one thing to scan"),
    ("zh-dash", "warn", "破折号（——）", "用句号、逗号，或者不用；最多一个"),
    ("zh-length", "warn", "回复超过 90 字", "一条回复只说一件事"),
    ("zh-particle-floor", "hint", "整条回复没有语气词", "下一条写得口语一点；别为过检查硬加"),
]


def all_rules():
    out = [(r[0], r[1], r[3], r[4]) for r in rules_en.RULES]
    out += [(r[0], r[1], r[3], r[4]) for r in rules_zh.RULES]
    out += [(r[0], r[1], r[3], r[4]) for r in OPENER_RULES]
    out += WHOLE_TEXT_RULES
    return out


def _pos(text, i):
    line = text.count("\n", 0, i) + 1
    col = i - (text.rfind("\n", 0, i) + 1) + 1
    return line, col


def _finding(text, i, j, rid, sev, msg, fix):
    line, col = _pos(text, i)
    return {"rule": rid, "severity": sev, "line": line, "col": col,
            "match": text[i:j].strip()[:80], "message": msg, "fix": fix}


def _is_short(text):
    cjk = len(rules_zh.CJK.findall(text))
    en_words = len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text))
    return cjk < SHORT_CJK and en_words < SHORT_WORDS


def lint(text, mode="auto", disable=()):
    """Return a list of findings for one text. mode: auto | post | reply."""
    if mode not in ("auto", "post", "reply"):
        raise ValueError("mode must be auto, post or reply")
    norm = text.replace("’", "'").replace("‘", "'")  # same length, offsets stay valid
    off = set(disable)
    found = []

    for rid, sev, rx, msg, fix in rules_en.COMPILED + rules_zh.COMPILED + OPENERS_COMPILED:
        if rid in off:
            continue
        for m in rx.finditer(norm):
            found.append(_finding(text, m.start(), m.end(), rid, sev, msg, fix))

    whole = {r[0]: r for r in WHOLE_TEXT_RULES}
    short = mode == "reply" or (mode == "auto" and _is_short(text))
    cjk_count = len(rules_zh.CJK.findall(text))
    is_zh = cjk_count > 0 and cjk_count >= len(re.findall(r"[A-Za-z]", text)) / 3

    def add(rid, i, j):
        if rid not in off:
            _, sev, msg, fix = whole[rid]
            found.append(_finding(text, i, j, rid, sev, msg, fix))

    zh_dashes = [m for m in re.finditer("——", text)]
    if zh_dashes and (short or len(zh_dashes) > 1):
        for m in zh_dashes:
            add("zh-dash", m.start(), m.end())

    em = [m for m in re.finditer(r"(?<!—)—(?!—)", text)]
    if em and (short or len(em) > 2):
        for m in em:
            add("em-dash", m.start(), m.end())

    sentences = [(m.start(), m.end(), m.group()) for m in re.finditer(r"[^.!?\n]+[.!?]", text)]
    run = []
    for s in sentences:
        n = len(re.findall(r"[A-Za-z']+", s[2]))
        if 0 < n <= 3 and not rules_zh.CJK.search(s[2]):
            run.append(s)
        else:
            if len(run) >= 3:
                add("stacked-fragments", run[0][0], run[-1][1])
            run = []
    if len(run) >= 3:
        add("stacked-fragments", run[0][0], run[-1][1])

    for m in re.finditer(r"^#{1,6}[^\n]*", text, re.MULTILINE):
        if re.search(r"[\U0001F300-\U0001FAFF☀-➿]", m.group()):
            add("emoji-heading", m.start(), m.end())

    pos = 0
    for para in re.split(r"(\n\s*\n)", text):
        if not para.strip().startswith(("-", "*", "#", ">")) and len(re.findall(r"\*\*[^*\n]+\*\*", para)) > 2:
            add("decorative-bold", pos, pos + len(para))
        pos += len(para)

    if mode == "reply" and is_zh:
        if cjk_count > REPLY_CJK_MAX:
            add("zh-length", 0, len(text))
        if not rules_zh.PARTICLES.search(text):
            add("zh-particle-floor", 0, min(len(text), 20))

    found.sort(key=lambda f: (f["line"], f["col"], f["rule"]))
    return found


def _format(name, f):
    return f'{name}:{f["line"]}:{f["col"]}: {f["severity"]} {f["rule"]} "{f["match"]}" | {f["message"]}. Fix: {f["fix"]}'


STAR_LINE = ("If copy-lint helped, a GitHub star helps other writers find it: "
             "https://github.com/ipsion-labs/copy-lint")


def _star_ok():
    # One line, only for a person at a terminal: never in CI, pipes or --json.
    if os.environ.get("COPY_LINT_NO_STAR"):
        return False
    return hasattr(sys.stderr, "isatty") and sys.stderr.isatty()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="copy-lint",
                                 description="Flag AI-sounding patterns in a draft (English and Chinese).")
    ap.add_argument("files", nargs="*", help="files to check; none or '-' reads stdin")
    ap.add_argument("--mode", default="auto", choices=["auto", "post", "reply"],
                    help="reply = short-copy rules plus the Chinese reply length cap (default: auto)")
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    ap.add_argument("--strict", action="store_true", help="hints fail the run too")
    ap.add_argument("--disable", default="", help="comma-separated rule ids to skip")
    ap.add_argument("--list-rules", action="store_true", help="print every rule id and exit")
    a = ap.parse_args(argv)

    if a.list_rules:
        for rid, sev, msg, _ in all_rules():
            print(f"{rid:24} {sev:5} {msg}")
        return 0

    known = {r[0] for r in all_rules()}
    disable = [d.strip() for d in a.disable.split(",") if d.strip()]
    bad = [d for d in disable if d not in known]
    if bad:
        print(f"copy-lint: unknown rule id(s): {', '.join(bad)}", file=sys.stderr)
        return 2

    inputs = []
    for path in a.files or ["-"]:
        if path == "-":
            inputs.append(("<stdin>", sys.stdin.read()))
        else:
            try:
                with open(path, encoding="utf-8") as fh:
                    inputs.append((path, fh.read()))
            except OSError as e:
                print(f"copy-lint: {e}", file=sys.stderr)
                return 2

    results, failing = {}, 0
    for name, text in inputs:
        fs = lint(text, a.mode, disable)
        results[name] = fs
        failing += sum(1 for f in fs if f["severity"] == "warn" or a.strict)

    if a.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for name, fs in results.items():
            for f in fs:
                print(_format(name, f))
        total = sum(len(v) for v in results.values())
        print(f"{total} finding(s), {failing} failing", file=sys.stderr)
        if not failing and _star_ok():
            print(STAR_LINE, file=sys.stderr)
    return 1 if failing else 0


if __name__ == "__main__":
    sys.exit(main())
