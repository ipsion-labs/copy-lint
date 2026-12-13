# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Ipsion Labs
"""中文 patterns (去 AI 味). Written by the copy-lint authors from counted reviews of
short community replies; not part of the upstream English skill. Each rule:
(id, severity, regex, message, fix)."""
import re

M = re.MULTILINE

RULES = [
    ("zh-colon-reveal", "warn",
     r"(?:最大的体感|根子|关键|核心|本质|重点|秘诀|真相)(?:就)?(?:是|在于)\s*[:：]",
     "冒号揭晓（「关键在于：……」）", "直接把那句话说出来"),
    ("zh-binary-contrast", "warn",
     r"(?:不是|并非)[^，,。！？!?\n]{1,20}[，,]\s*(?:而)?是",
     "「不是 X，是 Y」句式", "直接说 Y；一篇里最多一次"),
    ("zh-insight-shape", "warn",
     r"真正的(?:关键|根子|问题|核心)|根子其实|大家(?:都)?(?:盯着|只看)[^，,。\n]{1,15}[，,]\s*其实",
     "制造洞见的句式", "删掉框架，只留事实"),
    ("zh-credential-opener", "warn",
     r"^\s*(?:我踩过(?:很多)?坑|我见过太多|我们卡最久的就是|我一直没想明白|我自己也是新手)",
     "资历/谦虚式开头", "从内容开始；亲身经历放到中间当一个细节"),
    ("zh-bottom-line-opener", "warn",
     r"(?:^|(?<=[。！？!?])|(?<=[。！？!?]\s))(?:说白了|说穿了|先说结论|一句话总结|总而言之|综上所述)",
     "「说白了」式开头", "直接说那句话"),
    ("zh-announce-question", "warn",
     r"想确认(?:一)?下|有个细节想问(?:一)?下|冒昧问(?:一)?下",
     "先预告再提问", "直接问，或者不问"),
    ("zh-long-list", "hint",
     r"[^、，,。！？\s]{1,8}(?:、[^、，,。！？\s]{1,8}){2,}",
     "三项以上的顿号列举", "只留读者需要的一两项"),
    ("zh-warm-tic", "hint",
     r"^\s*哈哈|太真实了",
     "常见的暖场口头禅", "最近几条用过就换掉"),
]

COMPILED = [(rid, sev, re.compile(rx, M), msg, fix) for rid, sev, rx, msg, fix in RULES]

PARTICLES = re.compile(r"[啊吧呗嘛哈呢呀啦哦诶噢喔]")
CJK = re.compile(r"[㐀-䶿一-鿿]")
