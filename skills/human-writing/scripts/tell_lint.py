#!/usr/bin/env python3
"""tell_lint.py - flag AI-writing tells in a draft before it goes out.

Usage:
  python3 tell_lint.py FILE [--kind KIND] [house rule flags] [--json]
  python3 tell_lint.py - --kind email < draft.txt    ("-" reads the draft from stdin)

KIND is one of email, outreach, staff, chat, card, article, product, social.
It only changes small things (spec-list labels such as "Size: Large" are
allowed in product and article copy).

House rule flags (all optional, off by default because they are one writer's
style, not universal tells):
  --ban-dashes        treat every em or en dash as a BLOCK
  --ban-colons        treat colons inside sentences as a BLOCK (times, ratios,
                      URLs and email header lines are ignored)
  --ban-semicolons    treat semicolons as a BLOCK
  --ban-exclamations  treat exclamation marks as a BLOCK
  --words-file PATH   extra banned words or phrases, one per line. Lines are
                      matched as whole words, case-insensitive. A line that
                      starts with "re:" is used as a regular expression.
                      Lines starting with # are comments.

Exit code 0 means no BLOCKs, 1 means at least one BLOCK, 2 means bad usage.
WARN lines never change the exit code. A WARN marks something that is
sometimes fine, such as "rather than" where the reader really holds the belief
being corrected, or one ordinary use of a word like "landscape". Check each.

A clean lint is a floor. It does not mean the draft sounds like its writer.
Write from a facts brief and real voice samples first, then lint, then read
it back once as the recipient.

Standard library only.
"""
import argparse
import json
import re
import statistics
import sys

# Vocabulary that clusters in model output across recent model eras. Any one
# word can be chance; several in one short piece is a strong sign.
WORDS = r"""delve|delves|delving|crucial|pivotal|robust|seamless(?:ly)?|leverag(?:e|es|ing)|unlock(?:s|ing)?|
elevat(?:e|es|ing)|showcas(?:e|es|ing)|underscor(?:e|es|ing)|testament|tapestry|landscape|realm|foster(?:s|ing)?|
bolster(?:s|ing)?|navigat(?:e|es|ing)(?= (?:the|this|these|your) (?:complex|challeng|world|landscape))|
game[- ]changer|cutting[- ]edge|holistic|multifaceted|intricate|nuanced|vibrant|meticulous(?:ly)?|commendable|
invaluable|streamlin(?:e|ed|es|ing)|empower(?:s|ing)?|harness(?:es|ing)?|genuinely|quietly|effortless(?:ly)?|
hassle[- ]free|peace of mind|furthermore|moreover|additionally|notably|importantly|ultimately|essentially|
in essence|at its core|comprehensive|world[- ]class|best[- ]in[- ]class|ensur(?:e|es|ing) that""".replace("\n", "")
WORD_RX = re.compile(r"\b(?:" + WORDS + r")\b", re.I)

# Words with common ordinary uses (a landscape gardener, comprehensive
# insurance). One hit is a WARN. Two or more in the same piece are a BLOCK.
SOFT_WORDS = {"landscape", "realm", "comprehensive", "nuanced", "ultimately", "essentially",
              "notably", "importantly", "additionally", "furthermore", "moreover", "quietly"}

PHRASES = [
    # Contrast and corrective framing, the most consistent tell in every source.
    (r"(?:\bnot|n't) (?:just|only|simply|merely)\b[^.!?\n]{0,90}\b(?:but|it'?s|it is|they'?re)\b",
     "contrast formula 'not just X but Y'"),
    (r",\s*not (?:just|only|simply)\b", "trailing ', not just X' contrast"),
    (r"\b(?:it|this|that)(?:'s| is| isn't| is not) (?:not|never) (?:about|just|only)\b", "'it's not about X' contrast"),
    (r"\bless (?:like|about) [^.!?\n]{1,40} and more (?:like|about)\b", "'less like X and more like Y'"),
    # Chatbot residue, meta and signposting.
    (r"\b(?:i hope (?:this|that) helps|hope this helps|happy to help|let me know if you have any (?:other |further )?questions|"
     r"if there'?s anything else|feel free to (?:reach out|get in touch|let me know)|don'?t hesitate to)\b", "stock closer"),
    (r"\b(?:here'?s the (?:thing|kicker|catch|key takeaway|short version|breakdown)|the bottom line\b|the takeaway\b|"
     r"let'?s (?:dive|break (?:this|it) down|take a look|explore)|in today'?s|it'?s worth (?:noting|mentioning)|"
     r"it'?s important to note|that being said|with that in mind|in conclusion|to sum up|to recap)\b",
     "signposting or filler transition"),
    (r"^(?:below (?:are|is|you'?ll find)|this (?:guide|post|article|page|email) (?:covers|explains|walks|shows)|"
     r"in this (?:guide|post|article))\b", "meta line describing the piece"),
    (r"\b(?:can help you|helps you to|designed to help|whether you'?re (?:a|an)\b)", "'can help you' or 'whether you're a'"),
    (r"\b(?:single most|the most powerful|truly|incredibly|absolutely essential)\b", "superlative or puffery"),
    (r"\b(?:great question|absolutely!|certainly!|of course!)", "chatbot reply opener"),
    # Significance tails and tidy reassurance.
    (r",\s*(?:making|ensuring|highlighting|reflecting|underscoring|showcasing|allowing|enabling|giving you|leaving you) "
     r"(?:it|them|you|your|the|a|sure)\b", "'-ing' significance tail"),
    (r"\b(?:so (?:there (?:won'?t|will be no) (?:any )?surprises?|you can (?:rest easy|relax|focus on what matters))|"
     r"in great shape|you'?re in good hands|nothing to worry about)\b", "tidy reassurance closer"),
    # Rhetorical question answered at once ("Too early? Never.").
    (r"\b[A-Z][^.!?\n]{2,40}\?\s+(?:Never|No|Yes|Not at all|Absolutely|Nope|Exactly)\b[.!]",
     "rhetorical question with instant answer"),
]
PHRASE_RX = [(re.compile(p, re.I | re.M), why) for p, why in PHRASES]

# Phrases that are a tell only in some uses. Reported as WARN, never BLOCK.
WARN_PHRASES = [
    (r"\brather than\b", "'rather than' corrective framing (keep only if the reader holds that belief)"),
]
WARN_PHRASE_RX = [(re.compile(p, re.I | re.M), why) for p, why in WARN_PHRASES]

DASH_RX = re.compile(r"[\u2014\u2013]")
COLON_RX = re.compile(r"(?<!\d):(?!\d)")
SEMI_RX = re.compile(r";")
EXCL_RX = re.compile(r"!")
BOLD_RX = re.compile(r"\*\*[^*]+\*\*|__[^_]+__")
LABEL_BULLET_RX = re.compile(r"^\s*[-*\u2022]\s*\*\*[^*]{2,60}\*\*", re.M)
HEADING_RX = re.compile(r"^#{1,6}\s", re.M)
TRIAD_RX = re.compile(r"\b[\w'-]+(?: [\w'-]+){0,3}, [\w'-]+(?: [\w'-]+){0,3},? and [\w'-]+(?: [\w'-]+){0,3}\b")
URL_RX = re.compile(r"https?://\S+|\S+@\S+\.\S+")
HEADER_LINE_RX = re.compile(r"^\s*(?:subject|to|from|cc|bcc|re)\s*:", re.I)
SPEC_LABEL_RX = re.compile(r"^\s*[-*\u2022]?\s*[A-Z][\w /()&-]{1,30}:\s")
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])|\n{2,}")
GREETING_RX = re.compile(r"^(?:hi|hello|hey|dear|thanks|kind regards|best|cheers)\b[^.!?]{0,30}$", re.I)
EXPLAIN_RX = re.compile(r"\b(?:so that|which means|because|, so |so you|so the|so it|so they|so we|that way)\b", re.I)

KINDS = ("email", "outreach", "staff", "chat", "card", "article", "product", "social")
PLAIN_KINDS = ("email", "outreach", "staff", "chat", "card")  # surfaces where people don't type markdown


def load_words_file(path):
    rules = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("re:"):
                rules.append((re.compile(line[3:].strip(), re.I), "house rule pattern"))
            else:
                rules.append((re.compile(r"\b" + re.escape(line) + r"\b", re.I), "house banned word"))
    return rules


def sentences(text):
    body = URL_RX.sub("URL", text)
    out = []
    for chunk in SENT_SPLIT.split(body):
        chunk = chunk.strip()
        if chunk and not GREETING_RX.match(chunk):
            out.append(chunk)
    return out


def rhythm(text):
    lens = [len(s.split()) for s in sentences(text) if len(s.split()) > 1]
    if len(lens) < 4:
        return {"n": len(lens)}
    mean = statistics.mean(lens)
    sd = statistics.pstdev(lens)
    return {"n": len(lens), "mean": round(mean, 1), "sd": round(sd, 1), "cv": round(sd / mean, 2),
            "short_le6": sum(n <= 6 for n in lens), "long_ge28": sum(n >= 28 for n in lens)}


def explain_density(text):
    """Share of sentences that carry their own reason (so, because, which means)."""
    ss = sentences(text)
    if not ss:
        return 0
    return round(sum(bool(EXPLAIN_RX.search(s)) for s in ss) / len(ss), 2)


def lint(text, kind="email", ban_dashes=False, ban_colons=False, ban_semicolons=False,
         ban_exclamations=False, house_rules=()):
    hits = []
    clean = URL_RX.sub("URL", text)
    warnings = []
    soft = []
    for m in WORD_RX.finditer(clean):
        if m.group(0).lower() in SOFT_WORDS:
            soft.append(m.group(0))
        else:
            hits.append(("word", m.group(0), "AI-era vocabulary"))
    if len(soft) >= 2:
        for w in soft:
            hits.append(("word", w, "AI-era vocabulary (several in one piece)"))
    elif soft:
        warnings.append(f'"{soft[0]}" is AI-era vocabulary unless used in its ordinary sense')
    for rx, why in WARN_PHRASE_RX:
        for m in rx.finditer(clean):
            warnings.append(f'"{m.group(0)}" {why}')
    for rx, why in PHRASE_RX:
        for m in rx.finditer(clean):
            hits.append(("phrase", m.group(0)[:90], why))
    for rx, why in house_rules:
        for m in rx.finditer(clean):
            hits.append(("house", m.group(0)[:90], why))

    dashes = list(DASH_RX.finditer(clean))
    if ban_dashes:
        for m in dashes:
            hits.append(("house", clean[max(0, m.start() - 20):m.end() + 20], "dash used as punctuation"))

    for line in clean.split("\n"):
        if HEADER_LINE_RX.match(line):
            continue
        if kind in ("product", "article") and SPEC_LABEL_RX.match(line):
            line = line.replace(":", " ", 1)
        if ban_colons:
            for m in COLON_RX.finditer(line):
                hits.append(("house", line[max(0, m.start() - 25):m.end() + 15], "colon in a sentence"))
        if ban_semicolons:
            for m in SEMI_RX.finditer(line):
                hits.append(("house", line[max(0, m.start() - 25):m.end() + 15], "semicolon"))
        if ban_exclamations:
            for m in EXCL_RX.finditer(line):
                hits.append(("house", line[max(0, m.start() - 25):m.end() + 5], "exclamation mark"))

    for m in LABEL_BULLET_RX.finditer(text):
        hits.append(("format", m.group(0)[:60], "bold-label bullet"))
    if kind in PLAIN_KINDS:
        for m in BOLD_RX.finditer(text):
            hits.append(("format", m.group(0)[:60], "bold text in a message"))
        for m in HEADING_RX.finditer(text):
            line = text[m.start():text.find("\n", m.start()) if "\n" in text[m.start():] else len(text)]
            hits.append(("format", line[:60], "heading in a message"))

    triads = TRIAD_RX.findall(clean)
    if len(triads) >= 2:
        warnings.append(f'{len(triads)} lists of three ({"; ".join(t[:50] for t in triads[:3])})')
    words = max(1, len(clean.split()))
    if not ban_dashes and len(dashes) >= 2 and len(dashes) * 300 / words >= 1:
        warnings.append(f"{len(dashes)} em or en dashes in {words} words (heavy dash use is a known tell)")
    r = rhythm(text)
    if r.get("cv") is not None and r["n"] >= 8 and r["cv"] < 0.35:
        warnings.append(f"even rhythm, sentence length SD {r['sd']} on mean {r['mean']} "
                        f"(cv {r['cv']}, human writing is usually above 0.45)")
    ed = explain_density(text)
    if ed >= 0.35:
        warnings.append(f"{int(ed * 100)}% of sentences explain their own reason (so, because, which means). Cut most of them")
    return {"blocking": hits, "warnings": warnings, "rhythm": r, "explain_density": ed}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Flag AI-writing tells in a draft.")
    ap.add_argument("file", nargs="?", default="-", help="file to check, or - for stdin")
    ap.add_argument("--kind", default="email", choices=KINDS)
    ap.add_argument("--ban-dashes", action="store_true")
    ap.add_argument("--ban-colons", action="store_true")
    ap.add_argument("--ban-semicolons", action="store_true")
    ap.add_argument("--ban-exclamations", action="store_true")
    ap.add_argument("--words-file", help="extra banned words or phrases, one per line")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args(argv)

    try:
        text = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
        house = load_words_file(args.words_file) if args.words_file else []
    except (OSError, re.error) as exc:
        print(f"tell_lint: {exc}", file=sys.stderr)
        return 2

    res = lint(text, args.kind, args.ban_dashes, args.ban_colons, args.ban_semicolons,
               args.ban_exclamations, house)
    if args.json:
        print(json.dumps(res, indent=1))
    else:
        for _typ, span, why in res["blocking"]:
            print(f'BLOCK [{why}] "{span}"')
        for w in res["warnings"]:
            print(f"WARN  {w}")
        print(f"rhythm {res['rhythm']}  explain_density {res['explain_density']}")
        print("CLEAN" if not res["blocking"] and not res["warnings"] else
              f"{len(res['blocking'])} blocking, {len(res['warnings'])} warnings")
    return 1 if res["blocking"] else 0


if __name__ == "__main__":
    sys.exit(main())
