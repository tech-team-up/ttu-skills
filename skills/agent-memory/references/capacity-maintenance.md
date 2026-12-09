# Capacity maintenance

Read this when a memory store is near its limit, a write was rejected, or a scheduled tidy is due.

## Why stores fill up

In many agents, memory is append-only. A background review adds entries every so often, and nothing ever consolidates or removes one. Growth is by design, so a store at 90% is behaving normally. The fault is hitting the limit, because many agents then reject the whole write batch and the facts in it are lost without an error the person sees.

Two consequences follow.

- Check the configured limit before building anything. Defaults are often a couple of thousand characters, sized for a personal assistant with a handful of facts. An agent running real operations outgrows that quickly, and pruning jobs built to hold a too-small number become a treadmill that runs forever.
- Trace the value from the defaults to the code that uses it. If nothing clamps it, raising it is a one-line change in the agent's own configuration. Note the old value so it can be put back, then read the limit back from the running agent, because many agents read config once at start-up.

The store is injected into every call, so a larger limit costs tokens on every turn. Put that trade to the owner once, then keep to their answer.

## Order of work

1. Raise the limit if it is undersized. This is the fix for hitting the wall.
2. Merge duplicates. Cheapest reclaim, loses nothing.
3. Refile procedures into skills. Reclaims the most.
4. Alert only near the limit, and only on the fault.

## When a write was rejected

Read the full error before acting. Three different causes produce the same alert.

- Over the limit. The facts in that batch were not saved. Take them from the rejected write itself, the text the agent wrote in that call, make room, then save them again. Don't trawl wider session history for them. If the batch held a secret value, drop the value and record only where it is stored. If it held text copied from an outside source (an email, a web page, a ticket), drop that too.
- Edit target not found. Something tried to patch an entry that has since been merged or moved. Search the skills for the old text. If it is there, nothing was lost. Check whether the failed edit was also carrying a new fact and file that fact properly.
- Blocked by a content filter. The entry matched a security pattern, so find out why before doing anything else. A secret value, a credential-shaped string or text copied from an outside source is what the filter exists to stop. Remove it and record only where the secret lives or what the fact is. Never rephrase an entry just to get it past the filter. If the filter seems wrong about a harmless fact, tell the owner what was blocked and leave the decision to them.

## Merging duplicates

- Back up the store first, to a dated copy outside the store's folder.
- Read every member of a duplicate cluster in full. Shared vocabulary is not duplication. Two entries that both mention the mailbox may hold different facts.
- Write one entry that keeps every unique identifier, path, address, date and decision from the members.
- Where members conflict, keep the newest state, after checking the evidence the entries name.
- Hold the store's lock while writing, write to a temporary file and swap it in, and abort if any member isn't found exactly once. Dry-run first and print the before and after for each cluster. Keep the backup until the reload check below passes, and tell the owner which entries were merged, refiled or removed.

## Refiling procedures into skills

Memory holds facts. Anything with a "first do this, then that" shape belongs in a skill.

1. Write the procedure into the skill for that job.
2. Read the skill back and confirm the procedure is there in full.
3. Replace the memory entry with a one-line pointer to the skill, or remove it if the skill is always loaded for that job.

Never delete from memory before the skill has been read back.

`scripts/memory_maintain.py` helps with step 3 for entries whose procedure is already in a skill. It applies a strict form of the safety gate below to find candidates: every sentence it would remove must appear word for word, together and in order, in one plainly stated part of the same skill file. A text check can't fully judge context, so it changes only the candidates you confirm by number, after reading each against the skill, and it backs the store up first.

## The safety gate

The dangerous move is deciding an entry is "already covered" and deleting a fact that isn't recorded anywhere else.

- Test only the text you are about to remove, token by token, against the file that supposedly covers it. A coverage percentage for the whole entry hides the one unique fact in the uncovered part.
- Require each token in the covering file, inside a sentence that states the same fact. A token found anywhere in the library is existence, and doesn't show the fact is recorded.
- Make sure your token check catches emails, domains, money amounts, dates, IDs and capitalised tag names. A path-based tokeniser misses all of them, so an entry can score fully covered while losing its whole list of status tags.
- Don't treat slash-joined words ("read/write/delete") as file paths, or they will block every compression forever.

## Verifying

- Reload the store through the agent's own loader, not by checking the file size. Compare entry counts with the backup.
- Watch the loader's log for entries it dropped. Merging two harmless entries can create one that matches a security pattern.
- When editing the user profile, check the tool is pointed at the profile and not at agent memory. Many memory tools default to one target.

## Alerting

- Alert when the store is near the wall (90% or more) or a write was rejected.
- Stay quiet in the maintenance job's working range. An alert that fires for days about work already scheduled trains people to ignore alerts.
- Have the maintenance job write a heartbeat on every run, including runs that found nothing to do, and alert if the heartbeat goes stale. "Nothing to do" and "never ran" must look different.
- If a store reaches the alert level between maintenance runs, the job's cadence or threshold is wrong. Change the job.
