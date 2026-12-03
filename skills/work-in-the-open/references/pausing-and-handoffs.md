# Pausing, delegated work and closing

## Pausing a job

When the owner says pause, hold, stop or delay, do all of this in the same turn.

1. Read what is running right now before stopping it, and note the exact step.
2. Stop the running turn and every helper agent the task started.
3. Kill background processes by their process ID. Stopping a turn does not stop child processes it launched in the background, so a build started seconds before the pause keeps going.
4. Pause scheduled jobs for the task and cancel any run already queued or in flight. Pausing usually stops future runs only.
5. Cancel outside work the task started (a build service, a queued import) through that service's own controls.
6. Don't lose state. Commit code, and check that stopping a container or service won't wipe data held only in memory or temporary storage. Leave it running and say why if it would.
7. Record a paused section in the task. Where it stopped, what was stopped, how to restart each piece, what was left running on purpose, and anything that will go stale while paused (sign-in tokens, temporary links).
8. Re-check afterwards. No matching processes, no running outside builds, schedules as intended.
9. If the owner gave a date, set the task to resume on that date through the tracker or a scheduled job attached to the task.

A one-off scheduled job keeps its date while paused. On resume, move it to the next equivalent slot and read back its next run time before saying when it runs. Check what anyone was told in the meantime so the new time matches.

## Resuming

- Read the live state before doing anything. A step in flight at the pause may have finished afterwards, and a routine's next scheduled run may already have started in parallel. Do only what hasn't been done.
- Resume as one focused pass. Establish what is already live, measure the outcome the owner cares about, fix only what still fails, then send for review.

## Following delegated work through

- The parent task stays open across every helper's return. A helper finishing is a step, and the owner should never have to chase progress through integration, deployment and the real user-visible outcome.
- A lesson that turns up late becomes a new item on the parent's acceptance list. A finished helper can't be steered.

Checking what a helper or sibling task reports is in the done-means-verified skill (its reference on reviewing delegated work). Briefing helpers and salvaging a cut-off one is in helper-agent-briefs.

## Closing a task cleanly

When the owner says a task is done or no longer needed, cut every feed into it in the same turn.

- Scheduled jobs whose instructions name the task or post into it. Point them elsewhere or have them report in their own output.
- Inbox or monitoring routines that route matching messages to the task. Tell them the task is closed and what to do with that mail now.
- Watchers and pollers started for it. Stop and remove them.

Each feed left running reopens the task and sends it back to the owner for review again.
