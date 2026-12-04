# Security

## Reporting a problem

If you find a security problem in a skill or script here, please report it privately rather than in a public issue. Use [Report a vulnerability](https://github.com/tech-team-up/ttu-skills/security/advisories/new) on the Security tab.

Please include the skill name, what you found and how to reproduce it.

## What counts

- A script that does something its skill doesn't say, such as a network call or a write outside its own folder.
- Instructions that could lead an agent to leak a secret, run an unsafe command or act without the owner's approval.
- Anything private that has slipped into a published file.

How we handle a leak once it's found is set out in [VETTING.md](VETTING.md#if-something-gets-through).
