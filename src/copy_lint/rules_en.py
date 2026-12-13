# SPDX-License-Identifier: MIT
# Rule names, word lists and example phrases in this file are derived from
# "no-ai-slop" by Peter Yang (MIT, https://github.com/petergyang/no-ai-slop,
# commit 000650b). See NOTICE and LICENSE-MIT. The regex encodings are by the
# copy-lint authors and are also released under the MIT terms of this file.
"""English patterns. Each rule: (id, severity, regex, message, fix)."""
import re

I = re.IGNORECASE | re.MULTILINE


def words(*ws):
    return r"\b(?:" + "|".join(ws) + r")\b"


BANNED = words(
    r"delv(?:e|es|ed|ing)", r"foster(?:s|ed|ing)?", r"leverag(?:e|es|ed|ing)", r"utiliz(?:e|es|ed|ing)",
    r"facilitat(?:e|es|ed|ing)", r"empower(?:s|ed|ing)?", r"streamlin(?:e|es|ed|ing)", r"robust",
    r"cutting-edge", r"paradigm shift", r"game[- ]changer", r"this is huge", r"this changes everything",
    r"tapestry", r"realm", r"beacon", r"multifaceted", r"meticulous(?:ly)?", r"intricate", r"paramount",
    r"transformative", r"elevat(?:e|es|ed|ing)", r"embark(?:s|ed|ing)?", r"supercharg(?:e|es|ed|ing)",
    r"harness(?:es|ed|ing)?", r"ever-evolving",
)

EMPTY_ADVERBS = words("just", "literally", "honestly", "simply", "actually", "truly", "fundamentally",
                      "importantly", "crucially", "inherently", "inevitably")

EMPTY_PHRASES = words(
    r"it'?s worth noting", r"it'?s important to note", r"at the end of the day", r"when it comes to",
    r"at its core", r"in today'?s world", r"in the age of", r"in the world of", r"the reality is",
    r"the truth is", r"in terms of", r"with regard to", r"in order to", r"going forward",
    r"in this article", r"let'?s dive in",
)

RULES = [
    ("banned-word", "warn", BANNED,
     "Word on the banned list", "Use the plain word, or say what actually happens"),
    ("empty-phrase", "warn", EMPTY_PHRASES,
     "Phrase that delays the point", "Cut it and start with the point"),
    ("empty-adverb", "hint", EMPTY_ADVERBS,
     "Often-empty adverb", "Cut it unless it carries emphasis or the writer's rhythm"),
    ("binary-contrast", "warn",
     r"\b(?:is|was|are|it'?s|it is|it was)\s+not\s+[^.;!?\n]{1,60}?[.,;]\s+(?:it'?s|it is|it was|this is|that'?s)\s+\w"
     r"|\b(?:isn'?t|wasn'?t|aren'?t)\s+[^.;!?\n]{1,60}?[.,;]\s+(?:it'?s|it is|it was|they'?re|that'?s)\s+\w"
     r"|\bnot (?:just|only) [^.;!?\n]{1,60}?,?\s+but (?:also )?\w",
     "Binary contrast (\"not X, it's Y\")", "State Y directly"),
    ("throat-clearing", "warn",
     words(r"here'?s the thing", r"here'?s what I mean", r"let me be clear", r"I'?ll be honest",
           r"the uncomfortable truth is", r"let'?s be honest"),
     "Throat-clearing opener", "Cut it and state the point"),
    ("faux-insight", "warn",
     words(r"(?:this is )?the part most people skip", r"what most people get wrong",
           r"here'?s what nobody tells you", r"what nobody tells you", r"the part everyone misses",
           r"most people don'?t realize"),
     "Faux-insight setup", "Drop the setup; let the claim stand on its own"),
    ("colon-reveal", "warn",
     r"(?:^|(?<=[.!?]\s))(?:The|My|Our|One|That|This|Here'?s)\s(?:[\w'-]+\s){0,5}[\w'-]+:[ \t]+[a-z]",
     "Colon reveal (\"The best part: it learns\")", "Say it as one plain sentence"),
    ("superficial-analysis", "warn",
     r",\s+(?:highlighting|underscoring|reflecting|showcasing|emphasizing|signaling|signalling)\b",
     "Trailing -ing clause that claims meaning", "Replace with what the change lets people do"),
    ("puffery", "warn",
     words(r"stands? as a testament", r"a testament to", r"marks? a pivotal moment", r"plays? a (?:vital|crucial|pivotal|key) role",
           r"solidif(?:y|ies) its position", r"underscores? (?:its|the) significance"),
     "Importance puffery", "State the fact and let the reader judge"),
    ("metadiscourse", "warn",
     words(r"that last part matters more than it sounds", r"the key point is", r"as you can see",
           r"this distinction matters", r"in other words"),
     "Tells the reader how to read the text", "Delete the aside, or replace it with support"),
    ("weasel", "warn",
     words(r"experts agree", r"industry reports suggest", r"many argue", r"widely regarded as",
           r"studies show", r"research shows", r"it is widely believed"),
     "Weasel attribution", "Name the source or cut the claim"),
    ("fake-strong-verb", "warn",
     words(r"serves? as(?: a| an| the)?", r"stands? as(?: a| an| the)?", r"functions? as(?: a| an| the)?"),
     "Fake-strong verb", "Use \"is\"/\"has\", or say what it does"),
    ("negative-listing", "warn",
     r"\bNot an? [^.!?\n]{1,40}[.!?]\s+Not an? [^.!?\n]{1,40}[.!?]",
     "Negative listing (\"Not a X. Not a Y. A Z.\")", "Just say Z"),
    ("dramatic-fragmentation", "warn",
     r"\bThat'?s it\.\s+That'?s the whole thing\b|[.!?]\s+And [^.!?\n]{1,30}[.!?]\s+And [^.!?\n]{1,30}[.!?]",
     "Dramatic fragmentation", "Use complete sentences"),
    ("rhetorical-setup", "warn",
     r"\b(?:what if I told you\b|think about it:|plot twist:|the (?:result|answer|catch|kicker|twist|secret)\?)",
     "Rhetorical setup", "Drop it and make the point"),
    ("summary-ending", "warn",
     r"^[ \t]*(?:In conclusion|In summary|To sum up|Ultimately|Overall)\b,?",
     "Summary-recap ending", "End on the last concrete point instead"),
]

CASE_SENSITIVE = {"colon-reveal"}  # the reveal is a lowercase word after the colon

COMPILED = [(rid, sev, re.compile(rx, re.MULTILINE if rid in CASE_SENSITIVE else I), msg, fix)
            for rid, sev, rx, msg, fix in RULES]
