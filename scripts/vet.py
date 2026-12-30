#!/usr/bin/env python3
"""Vet every file in this repo before it is published.

Checks, in order:
  1. Structure. Each skill is skills/<name>/SKILL.md with valid frontmatter
     (Agent Skills spec), allowed file types, sane sizes, no symlinks.
  2. Secrets. Key, token and private-key shapes.
  3. Privacy. Email addresses, IP addresses, private hostnames, home-folder
     paths, phone numbers, document IDs, ticket references, money amounts,
     dates and links to domains that are not on the allowlist.
  4. Private term list (optional, maintainers only). Set TTU_SKILLS_DENYLIST
     to a file of terms that must never appear (names, domains, hosts).
     The list itself is never committed here.
  5. Install scanners. Agents scan a skill before they install it, and
     Hermes Agent refuses some shapes even when forced (a pipe from echo,
     curl or wget into an interpreter, in a comment as much as in code). A
     quick built-in check catches those shapes for everyone. With
     TTU_HERMES_AGENT_DIR pointing at a Hermes Agent source checkout, every
     skill also goes through Hermes' own install scanner, and anything it
     would block or ask to force is a BLOCK here. --gate requires it.
  6. Review gate (--gate). Every skill, and the repo's other files, must match
     a recorded human review in vetting/approvals.json. Any edit after the
     review changes the hash and fails the gate until it is reviewed again.

Findings are BLOCK (never publishable) or REVIEW (publishable only once a
reviewer has accepted that exact finding in vetting/approvals.json).

Usage:
  python3 scripts/vet.py                 scan, print findings
  python3 scripts/vet.py --gate          scan + review gate (use before every push)
  python3 scripts/vet.py --hash <unit>   print the current hash of a unit
  python3 scripts/vet.py --strict        fail if the private term list is not loaded

Environment:
  TTU_SKILLS_DENYLIST    path to the private term list (maintainers)
  TTU_HERMES_AGENT_DIR   path to a Hermes Agent source checkout, for the
                         install-scanner check (required by --gate)

Standard library only. Exit code 0 means clean, 1 means something to fix.
"""
import argparse
import hashlib
import ipaddress
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
APPROVALS = ROOT / "vetting" / "approvals.json"
ALLOW_DOMAINS = ROOT / "vetting" / "allowed-domains.txt"

TEXT_EXT = {".md", ".py", ".sh", ".txt", ".json", ".yaml", ".yml", ".csv", ".toml", ".js", ".mjs"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif"}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}
SKIP_FILES = {"vetting/approvals.json"}  # holds hashes and accepted findings, not content
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_SKILL_LINES = 500
MAX_FILE_BYTES = 200_000

SECRET_PATTERNS = [
    ("private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("OpenAI-style key", r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}"),
    ("GitHub token", r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]{20,}"),
    ("Slack token", r"\bxox[abposr]-[A-Za-z0-9-]{10,}"),
    ("AWS access key", r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    ("Google API key", r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("JWT", r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    ("Stripe key", r"\b(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{16,}"),
    ("telephony account SID", r"\b(?:AC|SK)[0-9a-f]{32}\b"),
    ("credentialed URL", r"[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]+@[^\s/]+"),
    ("bearer token", r"(?i)\bbearer\s+[A-Za-z0-9._~+/-]{24,}"),
    ("assigned secret", r"(?i)\b(?:api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*['\"][^'\"\s<>{}$]{12,}['\"]"),
]

# Domains and addresses that are safe by definition.
SAFE_MAIL_DOMAINS = re.compile(r"(?:^|\.)(?:example\.(?:com|org|net)|example|test|invalid|localhost)$")
DOC_NETS = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24", "127.0.0.0/8", "0.0.0.0/32", "2001:db8::/32", "::1/128")]
PRIVATE_HOST_RE = re.compile(r"\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:ts\.net|local|lan|internal|intranet|corp|home\.arpa|localdomain)\b", re.I)
HOME_PATH_RE = re.compile(r"(?:/home/|/Users/|C:\\\\?Users\\\\?)([A-Za-z0-9._-]+)")
PLACEHOLDER_USERS = {"you", "user", "username", "me", "your-user", "yourname", "name", "<user>", "example", "alice", "bob", "runner"}
TILDE_DOT_RE = re.compile(r"~/\.[A-Za-z0-9_-]+")
PHONE_RE = re.compile(r"(?<![\w.:/-])\+?\(?\d[\d ().-]{8,16}\d(?![\w.:/-])")
SAFE_PHONE_RE = re.compile(r"07700\s?900\d{3}|555[\s.-]?01\d\d|\b0{6,}\b")
DOC_ID_RE = re.compile(r"(?<![A-Za-z0-9_-])1(?=[A-Za-z0-9_-]*[A-Z])(?=[A-Za-z0-9_-]*[a-z])(?=[A-Za-z0-9_-]*\d)(?:[A-Za-z0-9_-]{32}|[A-Za-z0-9_-]{43})(?![A-Za-z0-9_-])")
UUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)
HEX_ID_RE = re.compile(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{12,40}\b")
TICKET_RE = re.compile(r"\b[A-Z]{2,5}-\d{1,5}\b")
TICKET_OK = re.compile(r"\b(?:SHA|UTF|ISO|CVE|RFC|PEP|HTTP|TLS|SSL|MP|AES|GPT|BS|EN|IEC|ES|ECMA|WCAG|AA|AAA|IPV|X)-\d")
MONEY_RE = re.compile(r"(?:[£$€]\s?\d[\d,]*(?:\.\d+)?(?:\s?[kKmM])?|\b\d[\d,]*(?:\.\d+)?\s?(?:GBP|USD|EUR|CAD)\b)")
DATE_RE = re.compile(r"\b\d{1,2}\s(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\s20\d\d\b|\b20\d\d-\d\d-\d\d\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
URL_RE = re.compile(r"https?://([A-Za-z0-9.-]+)")
BARE_DOMAIN_RE = re.compile(r"\b((?:[a-z0-9-]+\.)+(?:com|co\.uk|uk|ca|net|org|io|app|dev|ai|xyz|info|biz|us|eu|de|fr|au|nz|london|shop|store|online|site|tech|cloud))\b", re.I)

# Shapes that agent install scanners refuse outright, wherever they appear
# (comments and usage text included). Show stdin with a redirect instead:
# `python3 tool.py - < draft.txt`.
INSTALL_SCANNER_PATTERNS = [
    ("pipe into an interpreter", r"\becho\s+[^\n]*\|\s*(?:sudo\s+)?(?:sh|bash|zsh|dash|ksh|python|perl|ruby|node)"),
    ("download piped into an interpreter", r"\b(?:curl|wget)\s+[^|\s][^\n]*\|\s*(?:sudo\s+)?(?:sh|bash|zsh|dash|ksh|python|perl|ruby|node)"),
]


class Finding:
    def __init__(self, level, unit, path, line, kind, text):
        self.level, self.unit, self.path, self.line, self.kind, self.text = level, unit, path, line, kind, text

    def key(self):
        return f"{self.path}:{self.kind}:{self.text}"

    def __str__(self):
        return f"{self.level:6} {self.path}:{self.line}  {self.kind}  {self.text!r}"


def load_allowed_domains():
    allowed = set()
    if ALLOW_DOMAINS.exists():
        for raw in ALLOW_DOMAINS.read_text().splitlines():
            d = raw.split("#", 1)[0].strip().lower()
            if d:
                allowed.add(d)
    return allowed


def domain_allowed(domain, allowed):
    domain = domain.lower().rstrip(".")
    if SAFE_MAIL_DOMAINS.search(domain):
        return True
    parts = domain.split(".")
    return any(".".join(parts[i:]) in allowed for i in range(len(parts)))


def load_denylist(strict):
    path = os.environ.get("TTU_SKILLS_DENYLIST")
    if not path:
        if strict:
            sys.exit("vet: TTU_SKILLS_DENYLIST is not set. The private term list must be loaded for --strict and --gate.")
        return []
    terms = []  # (level, compiled regex, needle or None)
    for raw in Path(path).expanduser().read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^(block|review)( re)?:\s*(.+)$", line)
        if not m:
            continue
        level, is_re, term = m.group(1).upper(), bool(m.group(2)), m.group(3)
        if is_re:
            terms.append((level, re.compile(term, re.I), None))
            continue
        pre = r"(?<![A-Za-z0-9])" if term[:1].isalnum() else ""
        post = r"(?![A-Za-z0-9])" if term[-1:].isalnum() else ""
        # Exact case for short capitalised terms that are also ordinary words.
        flags = 0 if (len(term) <= 4 and term[:1].isupper()) else re.I
        terms.append((level, re.compile(pre + re.escape(term) + post, flags), term.lower()))
    if strict and not terms:
        sys.exit("vet: the private term list is empty.")
    return terms


def hermes_scan(findings, required):
    """Run every skill through Hermes Agent's own install scanner.

    Returns a short label for the summary line. Anything the scanner rates
    critical or high (a blocked or must-force install for a community skill)
    becomes a BLOCK finding."""
    path = os.environ.get("TTU_HERMES_AGENT_DIR")
    if not path:
        if required:
            sys.exit("vet: TTU_HERMES_AGENT_DIR is not set. --gate needs a Hermes Agent source checkout "
                     "to run its install scanner. See VETTING.md.")
        return "Hermes scanner not run"
    path = Path(path).expanduser().resolve()
    sys.path.insert(0, str(path))
    try:
        from tools.skills_guard import scan_skill, should_allow_install
    except Exception as exc:  # any import failure means the check did not run
        sys.exit(f"vet: could not load the Hermes install scanner from {path}: {exc}. It needs the whole checkout and "
                 f"ruamel.yaml, which this Python ({sys.executable}) may not have. See VETTING.md, Enforcing it on every push.")
    try:
        rev = subprocess.run(["git", "-C", str(path), "log", "-1", "--format=%h %cs"],
                             capture_output=True, text=True, timeout=10).stdout.strip() or "unknown version"
    except Exception:
        rev = "unknown version"
    for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        unit = "skills/" + skill_dir.name
        result = scan_skill(skill_dir, source="github:tech-team-up/ttu-skills")
        allowed, _reason = should_allow_install(result)
        serious = [f for f in result.findings if f.severity in ("critical", "high")]
        for f in serious:
            findings.append(Finding("BLOCK", unit, f"{unit}/{f.file}", f.line, "Hermes install scan",
                                    f"{f.severity} {f.pattern_id}: {f.match[:100]}"))
        if (result.verdict != "safe" or allowed is not True) and not serious:
            findings.append(Finding("BLOCK", unit, unit, 0, "Hermes install scan",
                                    f"verdict {result.verdict}, install not allowed without confirmation"))
    return f"Hermes scanner {rev}"


def unit_of(rel):
    parts = rel.split("/")
    if parts[0] == "skills" and len(parts) > 2:
        return "skills/" + parts[1]
    return "repo"


def iter_files():
    for p in sorted(ROOT.rglob("*")):
        if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            continue
        if p.is_symlink():
            yield p, "symlink"
        elif p.is_file():
            yield p, "file"


def parse_frontmatter(text):
    if not text.startswith("---\n"):
        return None, "SKILL.md must start with a --- frontmatter block"
    end = text.find("\n---", 4)
    if end < 0:
        return None, "frontmatter block is not closed"
    fm, current = {}, None
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        if line.startswith((" ", "\t")) and current:
            fm[current] = (fm[current] + "\n" + line.strip()).strip()
            continue
        if ":" not in line:
            return None, f"frontmatter line is not key: value ({line!r})"
        k, v = line.split(":", 1)
        current = k.strip()
        fm[current] = v.strip().strip('"').strip("'")
    return fm, None


def check_structure(findings):
    if not SKILLS.is_dir():
        findings.append(Finding("BLOCK", "repo", "skills/", 0, "structure", "skills/ folder missing"))
        return
    for d in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        rel = f"skills/{d.name}"
        unit = rel
        sk = d / "SKILL.md"
        if not NAME_RE.match(d.name) or len(d.name) > 64 or "--" in d.name:
            findings.append(Finding("BLOCK", unit, rel, 0, "structure", "folder name must be lowercase-hyphen, 64 chars max"))
        if not sk.exists():
            findings.append(Finding("BLOCK", unit, rel, 0, "structure", "SKILL.md missing"))
            continue
        text = sk.read_text(encoding="utf-8")
        fm, err = parse_frontmatter(text)
        if err:
            findings.append(Finding("BLOCK", unit, rel + "/SKILL.md", 1, "frontmatter", err))
            continue
        extra = set(fm) - {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
        if extra:
            findings.append(Finding("BLOCK", unit, rel + "/SKILL.md", 1, "frontmatter", "fields outside the Agent Skills spec: " + ", ".join(sorted(extra)) + " (put them under metadata)"))
        if fm.get("name") != d.name:
            findings.append(Finding("BLOCK", unit, rel + "/SKILL.md", 1, "frontmatter", "name must match the folder name"))
        desc = fm.get("description", "")
        if not desc or len(desc) > 1024:
            findings.append(Finding("BLOCK", unit, rel + "/SKILL.md", 1, "frontmatter", "description must be 1 to 1024 characters"))
        if re.search(r"[<>]", desc):
            findings.append(Finding("BLOCK", unit, rel + "/SKILL.md", 1, "frontmatter", "description must not contain < or >"))
        if fm.get("license") != "MIT":
            findings.append(Finding("BLOCK", unit, rel + "/SKILL.md", 1, "frontmatter", "license: MIT is required"))
        n = text.count("\n") + 1
        if n > MAX_SKILL_LINES:
            findings.append(Finding("BLOCK", unit, rel + "/SKILL.md", n, "size", f"SKILL.md has {n} lines, keep it under {MAX_SKILL_LINES} and move detail to references/"))
        for ref in re.findall(r"\b((?:references|scripts|assets)/[A-Za-z0-9._/-]+)", text):
            if not (d / ref).exists():
                findings.append(Finding("BLOCK", unit, rel + "/SKILL.md", 0, "broken link", ref))


def scan_text(rel, unit, text, findings, allowed, denylist):
    lowered = text.lower()
    denylist = [t for t in denylist if t[2] is None or t[2] in lowered]
    for i, line in enumerate(text.splitlines(), 1):
        def add(level, kind, t):
            findings.append(Finding(level, unit, rel, i, kind, t.strip()[:120]))
        for kind, pat in SECRET_PATTERNS:
            for m in re.finditer(pat, line):
                add("BLOCK", "secret: " + kind, m.group(0))
        for m in EMAIL_RE.finditer(line):
            if not domain_allowed(m.group(0).split("@", 1)[1], set()):
                add("BLOCK", "email address", m.group(0))
        for m in IPV4_RE.finditer(line):
            try:
                ip = ipaddress.ip_address(m.group(0))
            except ValueError:
                continue
            if any(ip in n for n in DOC_NETS):
                continue
            add("REVIEW" if ip.is_private else "BLOCK", "IP address", m.group(0))
        for m in PRIVATE_HOST_RE.finditer(line):
            add("BLOCK", "private hostname", m.group(0))
        for m in HOME_PATH_RE.finditer(line):
            if m.group(1).lower() not in PLACEHOLDER_USERS:
                add("BLOCK", "home folder path", m.group(0))
        for m in TILDE_DOT_RE.finditer(line):
            add("REVIEW", "dot-folder path", m.group(0))
        for m in DOC_ID_RE.finditer(line):
            add("BLOCK", "document ID", m.group(0))
        for m in UUID_RE.finditer(line):
            if not re.fullmatch(r"[0-9a-f-]+", m.group(0)) or len(set(m.group(0).replace("-", ""))) > 3:
                add("REVIEW", "UUID", m.group(0))
        for m in HEX_ID_RE.finditer(line):
            if len(set(m.group(0))) > 4:
                add("REVIEW", "hex ID", m.group(0))
        for m in TICKET_RE.finditer(line):
            if not TICKET_OK.match(m.group(0)):
                add("REVIEW", "ticket reference", m.group(0))
        for m in PHONE_RE.finditer(line):
            digits = re.sub(r"\D", "", m.group(0))
            if len(digits) >= 10 and not SAFE_PHONE_RE.search(m.group(0)) and not re.fullmatch(r"(?:19|20)\d\d\d{6,}", digits):
                add("REVIEW", "phone number", m.group(0))
        for m in MONEY_RE.finditer(line):
            add("REVIEW", "money amount", m.group(0))
        for m in DATE_RE.finditer(line):
            add("REVIEW", "dated reference", m.group(0))
        seen = set()
        for m in URL_RE.finditer(line):
            host = m.group(1).lower()
            seen.add(host)
            if not domain_allowed(host, allowed):
                add("REVIEW", "link to unlisted domain", host)
        for m in BARE_DOMAIN_RE.finditer(line):
            host = m.group(1).lower()
            if host in seen or any(host.endswith("." + s) or s.endswith("." + host) or s == host for s in seen):
                continue
            if re.search(r"\.(?:py|md|json|sh|js|txt)$", host):
                continue
            if not domain_allowed(host, allowed):
                add("REVIEW", "unlisted domain", host)
        for level, rx, _needle in denylist:
            for m in rx.finditer(line):
                add(level, "private term" if level == "BLOCK" else "watch term", m.group(0))


def unit_hash(unit):
    h = hashlib.sha256()
    if unit == "repo":
        files = [p for p, kind in iter_files() if kind == "file" and unit_of(p.relative_to(ROOT).as_posix()) == "repo"
                 and p.relative_to(ROOT).as_posix() not in SKIP_FILES]
    else:
        files = sorted(p for p in (ROOT / unit).rglob("*") if p.is_file() and not any(x in SKIP_DIRS for x in p.parts))
    for p in sorted(files):
        h.update(p.relative_to(ROOT).as_posix().encode() + b"\0")
        h.update(p.read_bytes() + b"\0")
    return "sha256:" + h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--gate", action="store_true", help="also require a matching human review for every unit")
    ap.add_argument("--strict", action="store_true", help="fail unless the private term list is loaded")
    ap.add_argument("--hash", metavar="UNIT", help="print the hash of a unit (skills/<name> or repo)")
    ap.add_argument("--unit", metavar="UNIT", help="only report findings for this unit")
    args = ap.parse_args()

    if args.hash:
        print(unit_hash(args.hash))
        return 0

    allowed = load_allowed_domains()
    denylist = load_denylist(args.strict or args.gate)
    findings = []
    check_structure(findings)
    hermes_label = hermes_scan(findings, args.gate)
    units = set()
    for p, kind in iter_files():
        rel = p.relative_to(ROOT).as_posix()
        unit = unit_of(rel)
        units.add(unit)
        if rel in SKIP_FILES:
            continue
        if kind == "symlink":
            findings.append(Finding("BLOCK", unit, rel, 0, "structure", "symlinks are not allowed"))
            continue
        ext = p.suffix.lower()
        if p.stat().st_size > MAX_FILE_BYTES:
            findings.append(Finding("BLOCK", unit, rel, 0, "size", f"file is over {MAX_FILE_BYTES // 1000} KB"))
            continue
        if ext in IMAGE_EXT:
            if unit != "repo":
                findings.append(Finding("REVIEW", unit, rel, 0, "image", "check the image shows nothing private and has no metadata"))
            continue
        if ext not in TEXT_EXT and p.name not in {"LICENSE", ".gitignore", ".gitattributes", "pre-push", "CODEOWNERS"}:
            findings.append(Finding("BLOCK", unit, rel, 0, "file type", f"{ext or p.name} files are not allowed"))
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(Finding("BLOCK", unit, rel, 0, "file type", "not UTF-8 text"))
            continue
        if rel == "scripts/vet.py" or rel.startswith("vetting/"):
            # The scanner's own patterns and the allowlist describe what to catch.
            # Only secrets and the private list apply to them.
            sub = []
            scan_text(rel, unit, text, sub, set(), denylist)
            findings += [f for f in sub if f.kind.startswith("secret") or f.kind in ("private term", "watch term", "email address", "home folder path", "private hostname", "document ID")]
            continue
        scan_text(rel, unit, text, findings, allowed, denylist)
        if unit != "repo":
            for n, line in enumerate(text.splitlines(), 1):
                for kind, rx in INSTALL_SCANNER_PATTERNS:
                    if re.search(rx, line, re.I):
                        findings.append(Finding("BLOCK", unit, rel, n, "install scanner", f"{kind}: {line.strip()[:100]}"))

    approvals = json.loads(APPROVALS.read_text()) if APPROVALS.exists() else {}
    failed = False
    for f in findings:
        if args.unit and f.unit != args.unit:
            continue
        accepted = f.level == "REVIEW" and f.key() in set(approvals.get(f.unit, {}).get("accepted", []))
        if accepted:
            continue
        print(f)
        if f.level == "BLOCK" or args.gate:
            failed = True
    if args.gate:
        for unit in sorted(units):
            if args.unit and unit != args.unit:
                continue
            rec = approvals.get(unit)
            cur = unit_hash(unit)
            if not rec:
                print(f"GATE   {unit}  no recorded review. Follow VETTING.md and add it to vetting/approvals.json")
                failed = True
            elif rec.get("hash") != cur:
                print(f"GATE   {unit}  changed since its review ({rec.get('reviewed_on')}). Review again and update the hash")
                failed = True
        for unit in sorted(set(approvals) - units):
            print(f"GATE   {unit}  is in approvals.json but no longer exists. Remove the record")
            failed = True
    scope = [f for f in findings if not args.unit or f.unit == args.unit]
    blocks = sum(1 for f in scope if f.level == "BLOCK")
    reviews = sum(1 for f in scope if f.level == "REVIEW")
    print(f"\nvet: {blocks} block, {reviews} review findings, private list {'loaded' if denylist else 'NOT loaded'}, {hermes_label}, "
          f"{'gate on' if args.gate else 'gate off'}: {'FAIL' if failed else 'PASS'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
