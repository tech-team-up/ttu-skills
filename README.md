# TechTeamUp skills

[![skills.sh](https://skills.sh/b/tech-team-up/ttu-skills)](https://skills.sh/tech-team-up/ttu-skills)
[![MIT licence](https://img.shields.io/badge/licence-MIT-green.svg)](LICENSE)

Skills that make an AI agent better at working for you. With them it builds and keeps its own skills, remembers the right things, learns from your corrections, asks you for decisions in one tap, briefs helper agents, finishes work properly and writes like a person.

Skills for your own business's jobs work best when they're built around that business, so they aren't here. The skill-building skill shows your agent how to write them.

Each skill follows the [Agent Skills](https://agentskills.io) format, so it works with Claude Code, Hermes Agent, Codex, Cursor and any other agent that reads `SKILL.md` files.

They come from the [TechTeamUp](https://techteamup.com) project. We wrote them from our own day-to-day use, then rewrote each one so it holds the method and none of our private detail. Every file passes a written [vetting process](VETTING.md) before it is published.

## Install

With the [skills CLI](https://github.com/vercel-labs/skills), for most agents.

```
npx skills add tech-team-up/ttu-skills
npx skills add tech-team-up/ttu-skills --skill human-writing
```

In Claude Code, add the marketplace, then install a group.

```
/plugin marketplace add tech-team-up/ttu-skills
/plugin install build-your-agent@ttu-skills
```

The groups are `build-your-agent`, `work-with-your-agent` and `trustworthy-work`.

In [Hermes Agent](https://hermes-agent.nousresearch.com), add the repo as a tap, then install by name.

```
hermes skills tap add tech-team-up/ttu-skills
hermes skills install tech-team-up/ttu-skills/skills/human-writing
```

Hermes scans each skill before it installs it. Every skill here is checked against that scan before release and installs without `--force`.

The skills are also on [ClawHub](https://clawhub.ai/tech-team-up). Every skill there is published under the same name except Done Means Verified, which is listed as `verify-before-done`.

```
clawhub install @tech-team-up/human-writing
```

## Skills

<!-- SKILLS:START -->

### Build and improve your agent

- [skill-building](skills/skill-building/SKILL.md). Write skills your agent opens at the right moment and then follows, and keep the library tidy as it grows.
- [learn-from-practitioners](skills/learn-from-practitioners/SKILL.md). Before a new kind of job, the agent finds out how the people best at it work now and turns that into steps.
- [standing-rules](skills/standing-rules/SKILL.md). A short rules file the agent reads every session, with clear approval limits and nothing stale in it.
- [agent-memory](skills/agent-memory/SKILL.md). What goes in memory, the profile, skills or task notes, so the agent remembers the right things and stays lean.
- [learning-from-corrections](skills/learning-from-corrections/SKILL.md). Each correction you give gets fixed at its source and saved in the right place, so you never give it twice.
- [feedback-loop](skills/feedback-loop/SKILL.md). Work out which feedback matters to the business and its goals, fix what caused it, then check the fix worked.
- [prompt-writing](skills/prompt-writing/SKILL.md). Prompts for real work that give the model the evidence, the limits and how its output will be checked.
- [model-comparison](skills/model-comparison/SKILL.md). Compare models or workflows on the same real tasks, prove which model actually ran, and judge on quality first.

### Work with your agent

- [asking-the-owner](skills/asking-the-owner/SKILL.md). Questions you can answer in one tap, with everything needed to decide, and none the agent could answer itself.
- [work-in-the-open](skills/work-in-the-open/SKILL.md). Every job in a tracked task with an honest status and a one-line summary, so nothing runs out of sight.
- [estimating-agent-work](skills/estimating-agent-work/SKILL.md). Honest time estimates for AI agent work, from past tasks and the plan, updated as steps finish and checked against actuals.
- [helper-agent-briefs](skills/helper-agent-briefs/SKILL.md). Briefs that bring finished work back from subagents, in slices small enough to resume if one gets cut off.
- [agent-handoffs](skills/agent-handoffs/SKILL.md). Pass work to another agent or a person with a short, checked handoff instead of a dump of old chat.
- [turn-work-into-routines](skills/turn-work-into-routines/SKILL.md). Turn a job done once into a routine that runs on its own, with every trap from the first run written in.
- [reliable-scheduled-jobs](skills/reliable-scheduled-jobs/SKILL.md). Scheduled jobs that prove they ran, stay quiet when all is well and speak up only on a real fault.
- [resource-management](skills/resource-management/SKILL.md). Make the most of money, time, people, attention, stock, space and allowances, without running out or wasting them.
- [owners-best-interests](skills/owners-best-interests/SKILL.md). Look after the owner's money, time, health, privacy and legal position, and take their side openly in grey areas.
- [thinking-ahead](skills/thinking-ahead/SKILL.md). See what a decision sets off, start slow things in time and suggest what to do next.
- [reading-examples](skills/reading-examples/SKILL.md). Takes your example the way you meant it, covers the cases you'd expect, and leaves alone what you didn't ask for.
- [keep-it-simple](skills/keep-it-simple/SKILL.md). Stops your agent overcomplicating things. Everything you asked for stays in, and every extra has to earn its place.
- [working-holistically](skills/working-holistically/SKILL.md). See the whole subject instead of just the example, so rules, plans and fixes work beyond the first case.

### Work you can trust

- [done-means-verified](skills/done-means-verified/SKILL.md). The agent only says done when every part of the request has been checked where you'd look at it.
- [evidence-led-diagnosis](skills/evidence-led-diagnosis/SKILL.md). Find the real cause of a fault with tests that could prove the agent wrong, then fix it at the source.
- [blocker-checks](skills/blocker-checks/SKILL.md). Before the agent says it's stuck or has no access, it tries every route it's allowed and checks the evidence.
- [evidence-led-reports](skills/evidence-led-reports/SKILL.md). Reports where every figure is checked against its source, facts are kept apart from guesses and gaps are named.
- [mistake-proofing](skills/mistake-proofing/SKILL.md). Makes anything hard to get wrong, by changing the thing instead of telling people to be careful.
- [clear-documents](skills/clear-documents/SKILL.md). Documents a busy reader understands in one pass, from a quote or report to instructions, a letter or a handbook.
- [human-writing](skills/human-writing/SKILL.md). Writing that reads like a person wrote it and says only what the reader needs, drafted from real facts in a real voice.
- [agent-secrets-safety](skills/agent-secrets-safety/SKILL.md). Passwords, keys and sign-in codes kept out of chat, logs and memory, with the narrowest access for each job.
- [backup-plan](skills/backup-plan/SKILL.md). Have a way back and another way forward for anything that matters, and know when to switch.
<!-- SKILLS:END -->

## How the skills are written

- Each one is a method with checks, built from what has worked in practice. Rules a model already follows are left out.
- `SKILL.md` holds the steps and stays short. Detail, templates and examples sit in `references/` and load only when needed.
- Anything with outside effects, such as sending, publishing, spending or deleting, is left for the owner to approve unless they have set a standing rule for it.
- Scripts are standard-library Python, make no network calls and change nothing outside the folder they run in.

## TechTeamUp

[TechTeamUp](https://techteamup.com) is free, open-source project and task management for people working alongside AI agents. Each job gets its own chat with your agent, a plain record of what it did and a clear status, so everyone stays on the same page. The code is at [tech-team-up/techteamup](https://github.com/tech-team-up/techteamup), and the [guides](https://techteamup.com/guides/) cover setting up a reliable agent.

## Contributing

Ideas, fixes and new skills are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [VETTING.md](VETTING.md) first. Every change is scanned and reviewed by a person before it is merged.

## Licence

[MIT](LICENSE)
