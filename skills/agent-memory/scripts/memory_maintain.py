#!/usr/bin/env python3
"""Reclaim space in a full agent memory file by turning entries a skill already documents into
one-line pointers to that skill.

Memory files fill up because procedures get saved there when they belong in skills. Those entries
are long and often already written down in a skill, so the memory copy adds nothing but pressure.
This script finds them and replaces each with its lead sentence plus a pointer to the skill, but
only when the skill already says everything the entry would lose.

An entry is compressed only when ALL of these hold:
  - it is longer than --oversized characters;
  - one skill file holds at least --min-cover of its distinctive tokens (emails, domains, money,
    dates, IDs, paths, identifiers, capitalised names), which picks the covering file;
  - every sentence of the part being REMOVED appears word for word, together and in the same order,
    in one part of that skill file that states things plainly: not in a code block or a quote, and
    not under a heading or lead-in like "Don't", "Never", "Wrong", "If ...", "Example" or "Q:".
    Spacing, line wrapping and list markers don't matter; letters, case, numbers and punctuation do,
    and a question never matches a statement;
  - the entry has a lead sentence short enough to keep.
Those entries are CANDIDATES. A text check can't fully judge context, so nothing changes until a
person or agent has read each candidate against the skill part it names and passes its number to
--confirm as NUMBER:ID, exactly as the report prints it. The ID is a fingerprint of the entry's
text, so a confirmation can't land on a different entry if the file changes. Anything else is
listed for refiling by hand. It never summarises or rewrites
wording, never deletes an entry, and never touches a store below --act-at of its limit.

It also lists likely duplicate pairs to merge by hand. Merging is the cheapest reclaim, but it
needs judgement, so the script doesn't do it.

Usage
  python3 memory_maintain.py MEMORY.md --skills ./skills --limit 20000 --sep "§"
  python3 memory_maintain.py MEMORY.md --skills ./skills --limit 20000 --sep "§" --apply --confirm 3:1a2b3c4d --backup-dir ./backups

Report-only by default. With --apply it backs the file up first, changes only the confirmed
entries (the rest of the file stays byte for byte), then reads the file back and checks the entry
count is unchanged. Stop the agent, or hold its memory lock, while it writes, so a save in between
is not lost. Standard library only.
"""
import argparse
import hashlib
import itertools
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

TOKEN_RES = [
    # Identity literals first: losing these is unrecoverable, and they are short.
    re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"),                                 # email addresses
    re.compile(r"\b(?:[\w-]+\.)+(?:com|net|org|io|ca|uk|co\.uk|dev|ai|app)\b"),  # domains
    re.compile(r"[£$€]\s?\d[\d,.]*\d|[£$€]\s?\d"),                               # money
    re.compile(r"\b\d{1,2}\s+[A-Z][a-z]{2,8}\s+\d{4}\b|\b\d{4}-\d\d-\d\d\b"),    # dates
    re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b"),
    re.compile(r"\b[A-Z]{2,}[A-Z0-9-]{2,}\b"),                                   # SKUs, ALL-CAPS IDs
    # Capitalised multi-word phrases: tag names, status labels, product names.
    re.compile(r"\b[A-Z][a-z]+(?:\s+(?:for|to|of|and|in)\s+[A-Z][a-z]+|\s+[A-Z][a-z]+)+\b"),
    # Structural tokens. A path needs a real path signal (an extension, a leading slash or an
    # api/v1 segment): slash-joined prose like "read/write/delete" is not a path.
    re.compile(r"\b[\w.-]+/[\w./-]*\.\w{2,4}\b|(?:^|[\s(`\"'])/[\w.-]+(?:/[\w.-]+)+|\b(?:api|v\d)/[\w./-]+"),
    re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b"),                            # snake_case
    re.compile(r"\b[A-Z][a-z]+(?:[A-Z][a-z]+)+\b"),                              # CamelCase
    re.compile(r"`([^`]{6,})`"),                                                 # backticked literals
]
IDENTITY_PATTERNS = 7      # the first seven are kept whatever their length
MIN_STRUCTURAL_LEN = 8
STOPWORDS = {"references", "skill", "skills", "readme", "https", "http"}
_MARKER = re.compile(r"^\s*(?:[-*+|]+|\d+[.)])\s+")
_FENCE = re.compile(r"^\s*(```|~~~)")
_HEADING = re.compile(r"^\s*#{1,6}\s+(.*)$")
# A section whose heading or lead-in line reads like this describes what NOT to do, a condition or
# a counter-example. Its sentences never count as covering a memory entry.
_NOT_PLAIN = re.compile(r"\b(don'?t|do not|never|avoid|wrong|bad|instead|incorrect|if|when|unless|except|only|"
                        r"mistakes?|pitfalls?|anti-?patterns?|not|no|example|examples|e\.g|q|question)\b", re.I)


def sentences(text):
    """The sentences of a piece of text. A new unit starts at a blank line or at a line that begins
    with a list or table marker; wrapped lines inside a unit are joined; each unit is split after
    . or ! followed by a space, or after ? (which stays, so a question never matches a statement).
    Trailing full stops, exclamation marks and spacing are dropped."""
    units, current = [], []
    for line in text.splitlines():
        if not line.strip():
            if current:
                units.append(" ".join(current))
            current = []
            continue
        if _MARKER.match(line):
            if current:
                units.append(" ".join(current))
            current = [_MARKER.sub("", line, count=1)]
        else:
            current.append(line.strip())
    if current:
        units.append(" ".join(current))
    out = []
    for unit in units:
        for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", unit).strip()):
            s = s.strip().rstrip(".! ").strip()
            if s:
                out.append(s)
    return out


def plain_sections(text):
    """-> [(label, [sentences])]: the parts of a skill file that state things plainly. Code fences
    and quoted lines are left out. A heading or a lead-in line ending in ':' starts a new part, and
    a part whose label reads like a warning, a condition or a counter-example is left out."""
    parts, label, body, in_fence = [], "(top)", [], False
    headings = []  # (level, text) of the headings above the current line

    def close():
        context = " / ".join([h for _, h in headings] + ([label] if label not in [h for _, h in headings] else []))
        if body and not _NOT_PLAIN.search(context):
            parts.append((context, sentences("\n".join(body))))

    for line in text.splitlines():
        if _FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence or line.lstrip().startswith(">"):
            continue
        heading = _HEADING.match(line)
        stripped = _MARKER.sub("", line, count=1).strip().strip("*_ ").strip()
        if heading:
            close()
            level = len(line.lstrip()) - len(line.lstrip().lstrip("#"))
            headings = [h for h in headings if h[0] < level] + [(level, heading.group(1).strip("*_ ").strip())]
            label, body = headings[-1][1], []
            continue
        if stripped.endswith(":") and len(stripped) < 120:
            close()
            label, body = stripped, []
            continue
        body.append(line)
    close()
    return parts


def find_run(needle, hay):
    """Index where the list needle appears as a contiguous run inside the list hay, else -1."""
    for i in range(len(hay) - len(needle) + 1):
        if hay[i:i + len(needle)] == needle:
            return i
    return -1


def distinctive_tokens(text):
    toks = set()
    for i, rx in enumerate(TOKEN_RES):
        for m in rx.findall(text):
            t = (m if isinstance(m, str) else m[0]).strip().strip("`.,;:()[]{}'\"")
            if t and t.lower() not in STOPWORDS and (i < IDENTITY_PATTERNS or len(t) >= MIN_STRUCTURAL_LEN):
                toks.add(t)
    return toks




def contains_word(haystack, needle):
    """Whole-word, case-insensitive, any run of spaces or line breaks matching a space:
    '$5' is not found in '$50' or '$5.50', '1 Dec' not in '11 Dec', 'db2' not in 'prod-db2'."""
    pattern = r"\s+".join(re.escape(part) for part in needle.split())
    before = r"(?<![\w.\-$\u00a3\u20ac])"  # a part of an email or path is fine: the whole one is checked too
    after = r"(?!\w|[.,\-/]\w)"
    return re.search(before + pattern + after, haystack, re.I) is not None


def split_entries(body, sep):
    """-> list of (start, end) spans of each entry's text inside body, with whitespace trimmed."""
    if sep:
        parts = re.split(r"(?m)(^\s*" + re.escape(sep) + r"\s*$)", body)
    else:
        parts = re.split(r"(\n\s*\n)", body)
    spans, pos = [], 0
    for i, part in enumerate(parts):
        if i % 2 == 0 and part.strip():
            lead = len(part) - len(part.lstrip())
            spans.append((pos + lead, pos + len(part.rstrip())))
        pos += len(part)
    return spans


def entries_of(body, sep):
    return [body[s:e] for s, e in split_entries(body, sep)]


class SkillIndex:
    def __init__(self, root):
        self.root = Path(root)
        self.files = {}
        for f in sorted(self.root.rglob("*.md")):
            if any(part.startswith(".") for part in f.relative_to(self.root).parts):
                continue  # hidden folders hold backups and caches, not live documentation
            try:
                self.files[f] = f.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                pass

    def best_cover(self, entry):
        """The ONE skill file that best documents the entry, and the share of its tokens found there.
        Tokens scattered across many unrelated files are not evidence the entry is written down."""
        toks = distinctive_tokens(entry)
        if len(toks) < 4:
            return None, 0.0
        best, best_score = None, 0.0
        for path, txt in self.files.items():
            score = sum(contains_word(txt, t) for t in toks) / len(toks)
            if score > best_score:
                best, best_score = path, score
        return best, best_score

    def covering_section(self, removed, cover):
        """The label of the part of the cover file that states every sentence of the REMOVED text,
        word for word, together and in the same order, outside code, quotes, warnings, conditions and
        examples. None when there is no such part."""
        wanted = sentences(removed)
        if not wanted:
            return None
        for label, said in plain_sections(self.files.get(cover, "")):
            if find_run(wanted, said) >= 0:
                return label
        return None

    def label(self, path):
        """How the pointer names the file: '<skill> skill' or '<skill> skill, references/x.md'."""
        folder = path.parent
        while folder != self.root and self.root in folder.parents and not (folder / "SKILL.md").exists():
            folder = folder.parent
        if folder != self.root and (folder / "SKILL.md").exists():
            skill, inner = folder.name, path.relative_to(folder).as_posix()
        else:
            rel = path.relative_to(self.root)
            skill = rel.parts[0] if len(rel.parts) > 1 else rel.stem
            inner = Path(*rel.parts[1:]).as_posix() if len(rel.parts) > 1 else ""
        return f"{skill} skill" + ("" if inner in ("", "SKILL.md") else f", {inner}")


def pointer_for(entry, ref):
    """Lead sentence plus a pointer. Never a paraphrase: a wrong summary is worse than a full store."""
    lead = re.split(r"(?<=[.;])\s", entry.strip())[0].strip()
    if not lead or len(lead) > 320:
        return None
    return f"{lead} Detail: {ref}."


def entry_id(entry):
    """A short fingerprint of an entry's text, so a confirmation can't land on a different entry."""
    return hashlib.sha256(entry.encode("utf-8")).hexdigest()[:8]


def likely_duplicates(ents, overlap, min_words=6):
    words = [set(re.findall(r"[A-Za-z0-9@._/-]{4,}", e.lower())) for e in ents]
    out = []
    for i, j in itertools.combinations(range(len(ents)), 2):
        a, b = words[i], words[j]
        if len(a) >= min_words and len(b) >= min_words:
            s = len(a & b) / min(len(a), len(b))
            if s >= overlap:
                out.append((s, i, j))
    return sorted(out, reverse=True)


def read_raw(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def write_atomic(path, body):
    mode = path.stat().st_mode & 0o777
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix="." + path.name + ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(body)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, path)
        dfd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("memfile", metavar="MEMORY_FILE", help="the memory file")
    ap.add_argument("--skills", required=True, help="the skills folder to check coverage against")
    ap.add_argument("--limit", type=int, required=True, help="the store's character limit")
    ap.add_argument("--sep", default="", help="entry separator on a line of its own (default: blank lines)")
    ap.add_argument("--act-at", type=float, default=0.75, help="act only at or above this share of the limit")
    ap.add_argument("--oversized", type=int, default=700, help="only entries longer than this are candidates")
    ap.add_argument("--min-cover", type=float, default=0.6, help="share of an entry's tokens the skill file must hold")
    ap.add_argument("--dup-overlap", type=float, default=0.45, help="word overlap that marks a likely duplicate")
    ap.add_argument("--apply", action="store_true", help="compress the candidates listed in --confirm")
    ap.add_argument("--confirm", default="", help="comma-separated candidate numbers a person or agent has checked")
    ap.add_argument("--backup-dir", help="where backups go (required with --apply)")
    opts = ap.parse_args(argv)
    if opts.limit <= 0:
        ap.error("--limit must be more than 0")
    if opts.apply and not opts.backup_dir:
        ap.error("--apply needs --backup-dir")
    confirmed = {}
    for item in (x.strip() for x in opts.confirm.split(",") if x.strip()):
        number, _, ident = item.partition(":")
        if not number.isdigit() or not re.fullmatch(r"[0-9a-f]{8}", ident):
            ap.error("--confirm takes NUMBER:ID pairs exactly as the report prints them, e.g. --confirm 3:1a2b3c4d")
        confirmed[int(number)] = ident
    if opts.apply and not confirmed:
        ap.error("--apply needs --confirm with the NUMBER:ID of each candidate you have checked")

    store = Path(opts.memfile).resolve()  # a symlinked store is written through to its target
    body = read_raw(store)
    spans = split_entries(body, opts.sep)
    ents = [body[s:e] for s, e in spans]
    used = len(body)
    share = used / opts.limit
    print(f"{store.name}: {used}/{opts.limit} characters ({share:.0%}), {len(ents)} entries")
    if share < opts.act_at:
        print(f"Below {opts.act_at:.0%} of the limit. Nothing to do.")
        return 0

    index = SkillIndex(opts.skills)
    safe, unsafe = [], []
    for n, e in enumerate(ents):
        if len(e) <= opts.oversized:
            continue
        cover, score = index.best_cover(e)
        if not cover or score < opts.min_cover:
            unsafe.append((e, index.label(cover) if cover else "-", [f"no skill file holds {opts.min_cover:.0%} of it"]))
            continue
        ptr = pointer_for(e, index.label(cover))
        if not ptr or len(ptr) >= len(e):
            unsafe.append((e, index.label(cover), ["no short lead sentence to keep"]))
            continue
        lead = ptr.split(" Detail: ")[0]
        removed = e[len(lead):] if e.startswith(lead) else e
        section = index.covering_section(removed, cover)
        if section is None:
            unsafe.append((e, index.label(cover), ["no plain part of it states these sentences together"]))
        else:
            safe.append((n, ptr, f"{index.label(cover)}, part '{section}'", score))

    dups = likely_duplicates(ents, opts.dup_overlap)
    saving = sum(len(ents[n]) - len(p) for n, p, _, _ in safe)
    print(f"{len(safe)} candidates could become pointers (saves {saving} characters), {len(unsafe)} need a person, "
          f"{len(dups)} likely duplicate pairs")
    for n, p, ref, score in safe:
        lead = p.split(" Detail: ")[0]
        print(f"  CANDIDATE {n}:{entry_id(ents[n])}  [{len(ents[n])} -> {len(p)}] said in {ref} ({score:.0%})")
        print(f"      removes: {ents[n][len(lead):].strip() if ents[n].startswith(lead) else ents[n]}")
        print(f"      becomes: {p}")
    for e, ref, why in unsafe:
        print(f"  KEEP  [{len(e)}] {ref}: {', '.join(why[:12])} :: {e[:60]}...")
    if safe and not opts.apply:
        print("Read each candidate against the skill part named, then apply the ones that still hold with "
              "--apply --confirm NUMBER:ID[,NUMBER:ID] --backup-dir <folder>.")
    for s, i, j in dups[:20]:
        print(f"  DUP   {s:.2f} :: {ents[i][:50]}... || {ents[j][:50]}...")

    if not opts.apply:
        return 0
    current = {c[0]: entry_id(ents[c[0]]) for c in safe}
    wrong = [f"{n}:{i}" for n, i in sorted(confirmed.items()) if current.get(n) != i]
    if wrong:
        sys.exit(f"These don't match a current candidate (the file may have changed since the report), "
                 f"nothing written: {', '.join(wrong)}")
    chosen = [c for c in safe if c[0] in confirmed]
    safe = chosen
    bdir = Path(opts.backup_dir)
    bdir.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(bdir, 0o700)
    backup = bdir / f"{store.name}.{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}"
    with open(store, "rb") as src, open(backup, "xb") as dst:
        shutil.copyfileobj(src, dst)
    os.chmod(backup, 0o600)
    if read_raw(store) != body:
        sys.exit("The store changed while this ran. Nothing written. Run again with the agent stopped.")
    out = body
    for n, ptr, _, _ in sorted(safe, reverse=True):  # from the end, so earlier spans stay valid
        s, e = spans[n]
        out = out[:s] + ptr + out[e:]
    if len(entries_of(out, opts.sep)) != len(ents) or len(out) >= used:
        sys.exit("Refused: the entry count would change or the store would not shrink. Nothing written.")
    write_atomic(store, out)
    check = read_raw(store)
    if len(entries_of(check, opts.sep)) != len(ents):
        sys.exit(f"Check after writing FAILED. Restore from {backup}")
    print(f"Wrote {store.name}: {used} -> {len(check)} characters. Backup: {backup}")
    print("Now reload the store through the agent itself and confirm every entry loads.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
