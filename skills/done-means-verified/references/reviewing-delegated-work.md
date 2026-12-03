# Reviewing delegated work

Work done by a sub-agent, a coding tool, a cheaper fallback model or a scheduled job stays the parent's responsibility. The delegate's report is a claim. Accept it once you have checked it on the consumer's path.

## On return

1. Read the result, and look past the exit code. A tool can exit cleanly after refusing, or after writing instructions it never ran.
2. Re-read the source of truth yourself. For code that means the repo log, status and diff. For live changes it means the target system.
3. Re-run the acceptance checks from the parent list. A delegate's checklist covers only its slice.
4. Walk the user's path in a browser or through the real entry point. Passing tests prove the rules. Use of the product shows whether it is usable.
5. Verify a sample of external writes yourself, and all of them where the risk is high.
6. Finish any item the delegate reported as outside its scope. Delegates tend to report those and stop.
7. If the delegate finished while you were busy elsewhere, it is still your open task. Pick it up without waiting to be asked.
8. Treat a relayed note from a sibling task or helper ("X is live since this morning") as a self-report too. Read the live target before repeating it. One wrong detail in it means the rest needs checking.

## Failure patterns to check for

Each of these turns up repeatedly in delegated and fallback-model work.

- Fixes the reported instance and leaves sibling routes broken. Grep every caller of the changed path.
- A rewrite drops behaviour. Compare the old and new code's responsibilities line by line before accepting it.
- Test data left in live systems. Cleanup sweeps check records and miss accounts, invites and feature flags.
- Its own tool errors reported as clean results ("no errors found" after a query that failed to parse).
- A human-only blocker declared without trying the documented automated route.
- A suspected cause stated as fact in the summary. Vague wording turned into a specific date.
- Narrative counts that were never recomputed from live data.
- The immediate failure fixed while the job definition or prompt that caused it stays unchanged, so the next run repeats it.
- Fuzzy duplicate checks (punctuation or case variants of a name) that cause repeat actions.
- Watchers and scheduled jobs left running after their purpose ended.
- Hardening by blocklisting known bad names when the real fix removes the cause.
- State keyed by the wrong entity, so one record borrows another's context.
- Docs and notes placed wherever was convenient.

## Feed confirmed defects forward

Every review should make the next run better.

1. Before the first attempt, assemble a short acceptance contract. It holds the outcome, the audience, the evidence needed, fixed decisions, required checks and known past failures. Put the relevant prevention into the prompt, template or test the delegate uses.
2. After each review, separate real defects from false alarms, changed requirements and preferences. Check disputed findings against the source before changing accepted work.
3. For each confirmed defect, fix the work and fix the place it came from (the prompt, template, component, preflight check or test). If it was a one-off, record why no general change is needed.
4. A failure repeating after a targeted correction means the rule wasn't loaded, was contradicted or wasn't checked. Repair that path. Adding the same rule a second time doesn't fix it.
5. Keep approved parts of the work intact and combine compatible fixes in one round.
6. Confirm the next run actually reads the prevention change. A note that exists but isn't loaded prevents nothing.

## Status while a delegate runs

- Say what is running, whether the user needs to do anything, and what will bring the work back to you.
- Report stage changes as they happen (building, deploying, verifying, done, blocked).
- Say "deploying" only once the rollout has started.
- Separate live and verified, configured but unverified, and blocked.
- Promise a timed update only when a real notification mechanism exists.
