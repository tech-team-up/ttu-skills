# TechTeamUp skills

[![skills.sh](https://skills.sh/b/tech-team-up/ttu-skills)](https://skills.sh/tech-team-up/ttu-skills)
[![MIT licence](https://img.shields.io/badge/licence-MIT-green.svg)](LICENSE)

Skills that make an AI agent better at working for you. They cover how it builds and keeps its own skills, remembers the right things, learns from your corrections, asks you for decisions, briefs helper agents, finishes work properly and writes like a person.

They don't do one business's jobs for you. The skills for your own work should be built around your business, and the first skill here shows your agent how to write them.

Each skill follows the [Agent Skills](https://agentskills.io) format, so it works with Claude Code, Hermes Agent, Codex, Cursor and any other agent that reads `SKILL.md` files.

They come from the [TechTeamUp](https://techteamup.com) project. We wrote them from our own day-to-day use, then rewrote each one so it holds the method and none of our private detail. Every file passes a written [vetting process](VETTING.md) before it is published.

## Install

With the [skills CLI](https://github.com/vercel-labs/skills), for most agents.

```
npx skills add tech-team-up/ttu-skills
npx skills add tech-team-up/ttu-skills --skill human-writing
```

In Claude Code, install a group in one step.

```
/plugin install build-your-agent --marketplace tech-team-up/ttu-skills
/plugin install work-with-your-agent --marketplace tech-team-up/ttu-skills
/plugin install trustworthy-work --marketplace tech-team-up/ttu-skills
```

On an older Claude Code, run `/plugin marketplace add tech-team-up/ttu-skills` first, then `/plugin install build-your-agent@ttu-skills`.

In [Hermes Agent](https://hermes-agent.nousresearch.com), add the repo as a tap, then install by name.

```
hermes skills tap add tech-team-up/ttu-skills
hermes skills install tech-team-up/ttu-skills/skills/human-writing
```

Or copy a folder from `skills/` into your agent's skills folder by hand.

## Skills

<!-- SKILLS:START -->

### Build and improve your agent

- [skill-building](skills/skill-building/SKILL.md). Use when writing a new agent skill, fixing a skill the agent ignores or follows badly, saving a correction so it sticks, or tidying a skill library. Researches the job, writes a trigger description and checked steps, tests on a real job and keeps the skill lean.
- [learn-from-practitioners](skills/learn-from-practitioners/SKILL.md). Use before an unfamiliar task, before building a skill, or when handed a course, video or post with a method in it. Finds people with proven results, reads their transcripts, keeps the methods several agree on, checks claims against official docs and turns them into steps.
- [standing-rules](skills/standing-rules/SKILL.md). Use when writing, trimming or fixing an agent's standing rules file such as AGENTS.md, CLAUDE.md or the doctrine in a system prompt, or when the agent keeps breaking a rule it was given. Keeps the file short and current, with narrow approval limits.
- [agent-memory](skills/agent-memory/SKILL.md). Use when deciding what an agent should remember, saving something to memory or the user profile, tidying or consolidating memory, or when memory is full and writes fail. Routes each fact to one home, keeps every-turn memory small and treats remembered state as a pointer to re-check.
- [learning-from-corrections](skills/learning-from-corrections/SKILL.md). Use when the person you work for corrects you, rewrites your draft, rejects an option, asks "are you sure?" or repeats something they told you before. Fixes the item at its source and records the general lesson in the right place the same turn, so the correction is never needed twice.
- [prompt-writing](skills/prompt-writing/SKILL.md). Use when writing or fixing a prompt for a model doing real work, such as a system prompt, a classifier, a one-shot generation, an extraction or a scheduled job's prompt. Puts the outcome first, supplies the real material, states limits and checks, and tests on real cases before use.
- [model-comparison](skills/model-comparison/SKILL.md). Use when deciding whether to switch AI models, comparing two models or agent workflows, or testing whether a cheaper or faster setup is as good. Runs the same real tasks, has a senior judge read actual output and sources, proves which model really ran, and puts quality before cost.

### Work with your agent

- [asking-the-owner](skills/asking-the-owner/SKILL.md). Use when an agent needs its human to approve, decide or do something, such as sending an email, choosing an option, approving spend or typing a code. Rules out questions it can answer itself, then writes an ask the owner can answer in one tap.
- [work-in-the-open](skills/work-in-the-open/SKILL.md). Use when an agent starts real work for someone, reports progress, hands work to a helper or scheduled job, waits on someone, or is asked what it is working on. Keeps every job in a tracked task with an honest status, a current one-line summary and a review step, so nothing runs silently.
- [helper-agent-briefs](skills/helper-agent-briefs/SKILL.md). Use when handing work to a subagent, helper agent or coding agent, or splitting a big job across several. Writes self-contained briefs, sizes the slices, saves progress so a cut-off helper can be resumed, and checks what comes back before calling it done.
- [agent-handoffs](skills/agent-handoffs/SKILL.md). Use when handing work from one agent to another or to a person, passing a project on, writing a spec for someone else to build, or picking up work another agent started. Builds a curated handoff packet, keeps private memory out, and has the receiver confirm and re-verify live state.
- [turn-work-into-routines](skills/turn-work-into-routines/SKILL.md). Use when a job done once should become a repeatable process, an SOP or a scheduled routine, or someone says "do this every week" or "make this a process". Generalises from the first case, writes a full brief with every trap, and gives the routine one standing approval and a visible home.
- [reliable-scheduled-jobs](skills/reliable-scheduled-jobs/SKILL.md). Use when setting up, fixing or reviewing a recurring agent job such as a cron routine, a watcher, a scheduled report or a timed follow-up. Makes the job a full procedure, proves it on a real run, keeps it silent when healthy and catches the traps that make jobs fail without anyone noticing.

### Work you can trust

- [done-means-verified](skills/done-means-verified/SKILL.md). Use when finishing a task, about to say something is done, reporting status, or accepting work from a sub-agent or tool. Sets the completion standard, with an acceptance list, consumer-path checks, read-backs of every write and an honest report of what was not done.
- [evidence-led-diagnosis](skills/evidence-led-diagnosis/SKILL.md). Use when asked why something broke, why a number changed, whether something exists or works, or to find the cause of a fault. Diagnoses from direct evidence and decisive tests instead of proxy signals, memory or plausible stories.
- [blocker-checks](skills/blocker-checks/SKILL.md). Use when an agent is about to say it is blocked, has no access, can't do something or needs a login, new credentials or spend, or when a helper agent reports a blocker. Separates a failed route from a real blocker and reports a real one with the single action that clears it.
- [evidence-led-reports](skills/evidence-led-reports/SKILL.md). Use when asked for an audit, investigation, analysis, review, status report or a sheet someone must review and decide on. Reaches a defensible conclusion from first-party data, separates fact from inference, verifies every figure and builds the deliverable for the reader who acts on it.
- [human-writing](skills/human-writing/SKILL.md). Use when writing anything a person will read, such as an email, reply, outreach message, page, post, article or status update, and it must sound like a person wrote it. Writes from a facts brief in a real voice, cuts the shapes that give AI away and lints the draft before it goes out.
- [agent-secrets-safety](skills/agent-secrets-safety/SKILL.md). Use when an agent needs a password, API key, token or sign-in code, logs in to a site, saves a new credential, says it has no access, or a secret may have leaked. Keeps secrets in one store, out of chat, logs and memory, and checks identity and scope before acting.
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
