#!/usr/bin/env python3
"""Build the generated indexes from the skill folders and catalog.json.

Writes:
  skills.sh.json                    groups shown on skills.sh and in agent marketplaces
  .claude-plugin/marketplace.json   Claude Code plugin marketplace, one plugin per group
  README.md                         the skill list between the SKILLS markers
  skills.json                       a plain index (name, group, description, path) for websites and tools

Run after adding, renaming or regrouping a skill:  python3 scripts/build_index.py
Use --check to fail without writing when anything is out of date.
Standard library only.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "tech-team-up/ttu-skills"
START, END = "<!-- SKILLS:START -->", "<!-- SKILLS:END -->"


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    end = text.find("\n---", 4)
    block = text[4:end]
    out = {}
    sm = re.search(r'^\s+summary:\s*"?(.+?)"?\s*$', block, re.M)
    out["_summary"] = sm.group(1) if sm else ""
    m = re.search(r"^# (.+)$", text[end:], re.M)
    out["_title"] = m.group(1).strip() if m else path.parent.name
    for line in block.splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def main():
    check = "--check" in sys.argv
    catalog = json.loads((ROOT / "catalog.json").read_text())
    skills = {p.parent.name: frontmatter(p) for p in sorted((ROOT / "skills").glob("*/SKILL.md"))}
    grouped = [s for g in catalog["groups"] for s in g["skills"]]
    problems = []
    for s in grouped:
        if s not in skills:
            problems.append(f"catalog.json lists {s} but skills/{s}/SKILL.md does not exist")
    for s in skills:
        if not skills[s]["_summary"]:
            problems.append(f"skills/{s}/SKILL.md needs metadata.summary, one line for people browsing")
        if grouped.count(s) != 1:
            problems.append(f"skills/{s} must appear in exactly one group in catalog.json")
    if problems:
        print("\n".join(problems))
        return 1

    groups = [g for g in catalog["groups"] if g["skills"]]
    outputs = {}
    outputs["skills.sh.json"] = json.dumps({
        "$schema": "https://skills.sh/schemas/skills.sh.schema.json",
        "groupings": [{"title": g["title"], "description": g["description"], "skills": g["skills"]} for g in groups],
        "notGrouped": "bottom",
    }, indent=2) + "\n"
    outputs[".claude-plugin/marketplace.json"] = json.dumps({
        "name": "ttu-skills",
        "owner": {"name": "TechTeamUp", "url": "https://techteamup.com"},
        "metadata": {"description": "Agent skills from the TechTeamUp project, written from real day-to-day use.", "version": "1.0.0"},
        "plugins": [{
            "name": g["slug"],
            "description": g["description"],
            "source": "./",
            "strict": False,
            "skills": [f"./skills/{s}" for s in g["skills"]],
        } for g in groups],
    }, indent=2) + "\n"
    outputs["skills.json"] = json.dumps([
        {"name": s, "title": skills[s]["_title"], "summary": skills[s]["_summary"], "group": g["title"], "group_description": g["description"], "description": skills[s].get("description", ""),
         "path": f"skills/{s}", "url": f"https://github.com/{REPO}/tree/main/skills/{s}"}
        for g in groups for s in g["skills"]
    ], indent=2) + "\n"

    lines = []
    for g in groups:
        lines.append(f"### {g['title']}\n")
        for s in g["skills"]:
            desc = skills[s]["_summary"] or re.sub(r"\s+", " ", skills[s].get("description", ""))
            lines.append(f"- [{s}](skills/{s}/SKILL.md). {desc}")
        lines.append("")
    readme_path = ROOT / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    if START not in readme or END not in readme:
        print("README.md needs the SKILLS:START and SKILLS:END markers")
        return 1
    head, rest = readme.split(START, 1)
    _, tail = rest.split(END, 1)
    outputs["README.md"] = head + START + "\n\n" + "\n".join(lines) + END + tail

    stale = []
    for rel, content in outputs.items():
        path = ROOT / rel
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            stale.append(rel)
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
    if check and stale:
        print("out of date, run python3 scripts/build_index.py: " + ", ".join(stale))
        return 1
    print(f"{len(skills)} skills in {len(groups)} groups. " + (f"updated {', '.join(stale)}" if stale else "everything up to date"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
