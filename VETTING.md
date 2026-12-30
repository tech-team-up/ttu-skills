# Vetting

Every file in this repo is public. Before anything is published here it passes two gates, in this order. Both apply to every new skill, every edit to an existing one and every outside pull request.

1. An automated scan (`scripts/vet.py`).
2. A human review, recorded in `vetting/approvals.json` against a hash of the exact files reviewed.

A skill that changes after its review fails the gate until someone reviews it again. Nothing is merged or pushed to `main` while the gate fails.

## Why it is strict

The skills here are rewritten from a private library that runs real work for a small business. The method transfers. The facts behind it don't, and some of them would put real people or systems at risk if they leaked. So the rule is simple. A skill may teach anything, and it may reveal nothing about who wrote it, who they work for or how their systems are set up.

## What a published file must never contain

- Names of real people, companies, brands, clients, suppliers or websites connected to the maintainers. Use generic roles ("the owner", "a client", "a shop") and invented examples.
- Credentials of any kind, real or expired. Keys, tokens, passwords, connection strings, private keys, session cookies.
- Hostnames, server names, IP addresses (other than the documentation ranges 192.0.2.0/24, 198.51.100.0/24 and 203.0.113.0/24), usernames, account emails, home-folder paths, internal URLs.
- Opaque IDs that point at real things, such as document IDs, job IDs, ticket references and database row IDs.
- Prices charged or paid, revenue, volumes, contract terms or anything else commercial about a real business.
- Dates of internal events, incident stories or anything else that could be matched to a real person or business.
- Which specific services, vendors or accounts the maintainers use internally, or how access between them is arranged. A skill may name a well-known public tool as one option for the reader.
- Copied text from paid courses, books or other people's skills. Public sources are cited and linked, and the method is written in our own words.
- Scripts that call home, download and run code, need credentials to do their basic job, or change anything outside the folder they are run in without saying so.

Invented examples use example.com, the documentation IP ranges, reserved fictional phone numbers (such as 07700 900xxx in the UK or 555-01xx in the US) and made-up names.

## Gate 1. The automated scan

`scripts/vet.py` uses the Python standard library only. Run it from the repo root.

```
python3 scripts/vet.py            # scan and list findings
python3 scripts/vet.py --gate     # scan, then check every unit against its recorded review
python3 scripts/vet.py --unit skills/<name>   # one skill only
```

It checks five things.

1. Structure. Each skill is `skills/<name>/SKILL.md` with frontmatter that follows the [Agent Skills specification](https://agentskills.io/specification), a lowercase-hyphen name that matches its folder, a description under 1,024 characters, `license: MIT`, a SKILL.md under 500 lines, working links to its own `references/`, `scripts/` and `assets/` files, allowed file types only, no symlinks and no file over 200 KB.
2. Secrets. Private keys, common API key and token shapes, JWTs, credentialed URLs and hard-coded secret assignments.
3. Privacy patterns. Email addresses, IP addresses, private hostnames, home-folder paths, phone numbers, document IDs, UUIDs and long hex IDs, ticket references, money amounts, dated references and links to domains that aren't on `vetting/allowed-domains.txt`.
4. Install scanners. Agents scan a skill when someone installs it, and some refuse it outright. Hermes Agent's scanner, for one, blocks a skill that shows `echo` or a download piped into an interpreter anywhere in its files, a usage comment included, and `--force` doesn't override that. A skill people can't install is no use to them, so `vet.py` blocks these shapes itself and, given a Hermes Agent source checkout in `TTU_HERMES_AGENT_DIR`, runs every skill through Hermes' own install scanner. Anything that scanner would block or make the user force is a BLOCK. To show a script reading stdin, use a redirect such as `python3 tool.py - < draft.txt`.
5. A private term list. Maintainers keep a list of names, domains, hosts and other terms that must never appear here, outside this repo, and point the scanner at it with `TTU_SKILLS_DENYLIST`. The list is never committed, since the list itself would say what it protects. `--gate` refuses to run without it, or without the Hermes Agent checkout, so the gate can't be passed by accident on a machine that lacks either.

Each finding is either BLOCK or REVIEW.

- BLOCK findings are never published. Fix them by rewriting the text. Never by weakening the scanner, adding to the allowlist to make a finding go away, or editing the private list.
- REVIEW findings are things that are often fine (an invented example price, a link to a public study, a generic `~/.config` path) and sometimes aren't. Each one must be accepted by name in the skill's review record, or removed.

## Gate 2. The human review

A maintainer reads every file of the skill in full, as a stranger would, with the checklist below. Then they record the review.

### Checklist

1. Could anyone work out who wrote this, who they work for, where they are, or what they use? Read every example, number and anecdote with that question.
2. Is every REVIEW finding genuinely generic? Accept it by name, or rewrite it.
3. Does it say anything about how access, accounts or security are arranged in a real setup? Remove it.
4. Is every claim either common knowledge, tested by the maintainers, or cited to a public source with a working link?
5. Is anything copied from a course, book or another person's skill? Rewrite it in our own words and credit the source.
6. Do the scripts do only what the skill says, run without credentials, stay inside their folder and make no network calls the reader didn't ask for? Read every line. Does the skill install through an agent's normal install command without a warning or `--force`?
7. Is it useful to a stranger? Every rule should be something an agent wouldn't already do well by default. Cut generic advice.
8. Does it work for someone without our paid tools and data? Wherever a step needs data (search volumes, backlinks, rankings, analytics), the skill gives a free route, with any paid tool shown only as a faster option.
9. Does the description start with when to use it, in the words a person would use when asking for the job?
10. Does the writing follow the house style (plain statements, short, no marketing tone)?

### Recording it

```
python3 scripts/vet.py --hash skills/<name>
```

Add or update the skill's entry in `vetting/approvals.json` with that hash, the date, who reviewed it, the REVIEW findings accepted (copy the `path:kind:text` keys the scanner prints) and one line on anything notable. Files outside `skills/` (README, this file, the scanner itself) are one unit called `repo` and are reviewed the same way.

```json
{
  "skills/example-skill": {
    "hash": "sha256:...",
    "reviewed_on": "YYYY-MM-DD",
    "reviewer": "maintainer handle",
    "accepted": ["skills/example-skill/SKILL.md:money amount:£10"],
    "notes": "Invented example price only."
  }
}
```

Then run `python3 scripts/vet.py --gate`. It must print `PASS`.

## Enforcing it on every push

Maintainers install the repo's hook once per clone.

```
git config core.hooksPath .githooks
git config ttu.denylist /path/to/private-term-list
git config ttu.hermesAgent /path/to/hermes-agent
git config ttu.python /path/to/python
```

The scanner needs the `ruamel.yaml` package. The last line names a Python that has it, such as one in its own virtual environment, and can be left out if your usual `python3` does.

The line before it points at a clone of the [Hermes Agent source](https://github.com/NousResearch/hermes-agent). `.githooks/pre-push` updates that clone first, so each push is scanned by the version users have now, then runs `scripts/vet.py --gate` and stops the push if it fails.

## Outside contributions

Pull requests are welcome. Run `python3 scripts/vet.py` before opening one and fix any BLOCK findings. You won't have the private term list, so the scan you run is the public part. If you have a Hermes Agent source checkout, set `TTU_HERMES_AGENT_DIR` to it to run the install-scanner check as well. A maintainer then runs the full gate with the private list, does the human review and records it before merging. A pull request that changes a reviewed skill needs a fresh review, however small the change.

## If something gets through

If a private detail is ever found in a published file, a maintainer removes it from the files at once, rotates any credential involved (treat any leaked secret as compromised, even if it was already expired), rewrites the history if the detail is sensitive, and adds a rule to the scanner or the private list so the same kind of leak is caught next time. A leak is fixed at the check that missed it, not just in the file.
