# Finding the real limit

## Kinds of limit

| Kind | Examples | What to plan around |
|---|---|---|
| Renews on a date | Model usage plan, monthly API quota, build minutes | Finish useful work before it lapses, and keep some for the last day |
| Refills all the time | Requests or tokens a minute | Spread calls out. Waiting a few seconds is normal |
| Runs down once | Prepaid credits, one-off licences | Use before buying elsewhere. Note any expiry date |
| Fills up | Disk, mailbox, backup storage, database | What adds to it, and what removes it |
| Held while in use | Memory, queue places, browsers, connections | Give it back when idle. Cap the total |
| Paid whether used or not | Subscriptions, idle servers, add-ons | Compare with real use, then ask the owner |

## Questions that find the real one

1. Which words are in the error, and which limit do the provider's current docs tie them to?
2. Does another model, account or network address still work? That shows what the limit is attached to.
3. Does it clear after a minute, at a fixed hour or not at all?
4. What else called this service in the same period? Count your own apps and scheduled jobs.
5. Is the limit on the number of calls, or on how much each one moves or costs? A few large downloads can use up what thousands of small calls wouldn't.

## Look-alikes

- A network drop during a login renewal can mark a healthy account as finished. Check that the login server answers before trusting it.
- Some tools return a limit notice as if it were the model's answer. An answer with no tokens used, or one that is only a limit notice, is a failed call.
- A spending limit can send the same error code as a rate limit. Read the message and any detail code to tell them apart. If it's the budget, retrying won't help until somebody changes it or the period ends.
- "Everything is down" may mean only your network address is blocked. Test from somewhere else.
- If a tool says an allowance is used up and that seems unlikely, compare the provider's raw reply with the figure on screen. Units get misread.
- An empty list with no error is a failed reading until something else confirms it. A login can work and the page behind it still not load.

## Slow machine

Read these in order and stop when one explains it.

1. Is important work waiting? If nobody is held up, a high number isn't a fault.
2. Memory. Look for programs being stopped by the system, and heavy swapping.
3. Disk. Look for work stuck waiting while the processor is idle.
4. Processor. Add up use over the whole slow period, including jobs that have already ended. Whatever is on top when you look may have just arrived.
5. Queue. Compare places taken with work being done. Waiting jobs and idle browsers may be holding the rest.

## Where model usage goes

Record for each call the job, the account, the model, and the input, cached and output tokens. If your tool has a usage report, start with that. Then compare by day and by type of job.

- Has the number of steps gone up, or the cost of each step?
- How much is re-reading the same start of the conversation? Cached reading is cheaper, and on some services it doesn't count towards the limit per minute. Changing the start of the prompt between calls loses that.
- Which jobs woke up and found nothing to do?
- Which results were made twice?

A total that only ever adds up, such as a session's lifetime usage, can't tell you what happened today.
