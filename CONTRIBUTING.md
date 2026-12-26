# Contributing

Ideas, fixes and new skills are welcome. Open an issue first for a new skill so we can agree it fits before you write it.

## What makes a good skill here

- It covers everything its name and description promise, at home as well as at work where that applies, or says what it leaves out. The pull request names two unlike cases it was tried on.
- It's written from real use, and the lessons still hold outside the place they were learned.
- Each rule is something an agent wouldn't already do well on its own. Generic advice gets cut.
- `SKILL.md` holds the steps and rules and stays under 500 lines. Long examples, catalogues and templates go in `references/`.
- The description starts with when to use it, in the words a person would use when asking for the job.
- Plain writing. Short sentences, no marketing tone.

## Format

```
skills/<name>/
  SKILL.md
  references/   optional
  scripts/      optional, standard library only, no network calls or credentials
```

Frontmatter uses only the fields in the [Agent Skills specification](https://agentskills.io/specification).

```
---
name: <name>
description: Use when ... Then what it does.
license: MIT
metadata:
  summary: One line for people browsing the list, what they get from it.
  author: <you>
  version: "1.0"
---
```

## Before you open a pull request

```
python3 scripts/vet.py --unit skills/<name>
```

Fix every BLOCK finding. For each REVIEW finding, either remove it or explain in the pull request why it is safe. Read [VETTING.md](VETTING.md) for what may never be published. A maintainer runs the full gate and a human review before anything is merged, and any later change to a skill needs a fresh review.

Please add yourself as `metadata.author` on a skill you wrote. By contributing you agree your work is released under the MIT licence.
