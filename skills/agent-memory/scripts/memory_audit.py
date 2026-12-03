#!/usr/bin/env python3
"""Read-only audit of an agent memory or user-profile file.

Reports
  - total size, entry count and use against an optional character limit
  - the largest entries (candidates to refile into a skill)
  - likely duplicate pairs (word overlap), to merge by hand
  - entries written as imperatives (always, never, must ...), to reword as facts
  - entries holding secret-shaped strings, to replace with a vault item name

It never writes. Standard library only.

Usage
  python3 memory_audit.py MEMORY.md
  python3 memory_audit.py MEMORY.md --sep "§" --limit 5000
  python3 memory_audit.py USER.md --overlap 0.5 --json

Entries are split on --sep when given (a line holding only the separator),
otherwise on blank lines.

An entry that holds a secret-shaped string is never previewed in any section
or in --json output. It is listed by number only.
"""
import argparse
import json
import re
import sys
from itertools import combinations
from pathlib import Path

STOPWORDS = set(
    "a an and are as at be by for from has have in is it its of on or that the "
    "this to was were will with not no but if then so when which who what "
    "there their they them we our you your he she his her i me my".split()
)

IMPERATIVE_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:IMPORTANT[:!]?\s*)?"
    r"(always|never|must|do not|don't|make sure|remember to|ensure|you must|you should)\b",
    re.IGNORECASE,
)
SHOUTING_RE = re.compile(r"\b(?:ALWAYS|NEVER|MUST)\b|!{2,}")

SECRET_PATTERNS = [
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("assignment of a secret", re.compile(
        r"(?i)\b(?:password|passwd|pwd|secret|api[_ -]?key|token|bearer)\b\s*[:=]\s*\S{6,}")),
    ("prefixed API key", re.compile(r"\b(?:sk|pk|rk|ghp|gho|xox[abpr])[-_][A-Za-z0-9_-]{16,}")),
    ("JWT-shaped token", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")),
    ("long random string", re.compile(r"\b(?=[A-Za-z0-9+/_-]*\d)(?=[A-Za-z0-9+/_-]*[A-Za-z])[A-Za-z0-9+/_-]{40,}\b")),
]


def split_entries(text, sep):
    if sep:
        parts = re.split(r"^\s*" + re.escape(sep) + r"\s*$", text, flags=re.MULTILINE)
    else:
        parts = re.split(r"\n\s*\n", text)
    return [p.strip() for p in parts if p.strip()]


def words(entry):
    toks = re.findall(r"[a-z0-9][a-z0-9._@/-]*", entry.lower())
    return {t for t in toks if t not in STOPWORDS and len(t) > 2}


def overlap(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def preview(entry, n=90):
    one = " ".join(entry.split())
    return one if len(one) <= n else one[: n - 3] + "..."


def secret_kind(entry):
    for label, rx in SECRET_PATTERNS:
        if rx.search(entry):
            return label
    return None


def safe_preview(entries, flagged, i, n=90):
    """Preview entry i (1-based), unless it holds a secret-shaped string."""
    if i in flagged:
        return f"[entry #{i} held a secret-shaped string, preview withheld]"
    return preview(entries[i - 1], n)


def audit(text, sep, limit, threshold, top):
    entries = split_entries(text, sep)
    total = len(text)
    # Find secret-shaped entries first so no later section can preview them.
    flagged = {}
    for i, e in enumerate(entries, 1):
        kind = secret_kind(e)
        if kind:
            flagged[i] = kind
    report = {
        "chars": total,
        "entries": len(entries),
        "limit": limit,
        "use_pct": round(100 * total / limit, 1) if limit else None,
        "largest": [],
        "duplicates": [],
        "imperatives": [],
        "secrets": [],
    }
    sized = sorted(enumerate(entries, 1), key=lambda x: len(x[1]), reverse=True)
    report["largest"] = [
        {"entry": i, "chars": len(e), "preview": safe_preview(entries, flagged, i)}
        for i, e in sized[:top]
    ]
    vocab = [words(e) for e in entries]
    for (i, a), (j, b) in combinations(enumerate(vocab, 1), 2):
        score = overlap(a, b)
        if score >= threshold:
            report["duplicates"].append(
                {"entries": [i, j], "overlap": round(score, 2),
                 "a": safe_preview(entries, flagged, i, 60),
                 "b": safe_preview(entries, flagged, j, 60)})
    report["duplicates"].sort(key=lambda d: d["overlap"], reverse=True)
    for i, e in enumerate(entries, 1):
        if IMPERATIVE_RE.search(e) or SHOUTING_RE.search(e):
            report["imperatives"].append({"entry": i, "preview": safe_preview(entries, flagged, i)})
    # never print the matched value itself, only the entry number and kind
    report["secrets"] = [{"entry": i, "kind": k} for i, k in sorted(flagged.items())]
    return report


def print_report(r):
    head = f"{r['chars']} chars in {r['entries']} entries"
    if r["limit"]:
        head += f", {r['use_pct']}% of the {r['limit']} limit"
    print(head)
    print("\nLargest entries (refile procedures into skills):")
    for x in r["largest"]:
        print(f"  #{x['entry']:>3}  {x['chars']:>5} chars  {x['preview']}")
    print(f"\nLikely duplicates ({len(r['duplicates'])}), read both in full before merging:")
    for d in r["duplicates"]:
        i, j = d["entries"]
        print(f"  #{i} + #{j}  overlap {d['overlap']}\n      {d['a']}\n      {d['b']}")
    print(f"\nImperative wording ({len(r['imperatives'])}), reword as facts:")
    for x in r["imperatives"]:
        print(f"  #{x['entry']:>3}  {x['preview']}")
    print(f"\nSecret-shaped strings ({len(r['secrets'])}), replace with the vault item name:")
    for x in r["secrets"]:
        print(f"  #{x['entry']:>3}  {x['kind']} (value not shown)")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Read-only audit of an agent memory file.")
    ap.add_argument("path", type=Path)
    ap.add_argument("--sep", default=None, help="entry separator line, for example §")
    ap.add_argument("--limit", type=int, default=None, help="configured character limit")
    ap.add_argument("--overlap", type=float, default=0.45, help="duplicate threshold, 0 to 1")
    ap.add_argument("--top", type=int, default=5, help="how many largest entries to list")
    ap.add_argument("--json", action="store_true", help="print JSON")
    args = ap.parse_args(argv)
    try:
        text = args.path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"cannot read {args.path}: {exc}", file=sys.stderr)
        return 2
    report = audit(text, args.sep, args.limit, args.overlap, args.top)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_report(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
