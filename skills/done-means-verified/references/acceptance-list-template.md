# Acceptance list template

Copy this into the task tracker, the ticket or a file next to the work before you start. Keep it updated as evidence arrives. Fill the request field with the user's words verbatim.

```markdown
## Request (verbatim)
> paste the original request here

## Acceptance list
| # | Kind | Item (user's words where possible) | State | Evidence |
|---|------|------------------------------------|-------|----------|
| 1 | Outcome | Contact form sends enquiries to both sales inboxes | open | |
| 2 | Outcome | Old phone number removed site-wide | open | |
| 3 | Destination | Change live on example.com, caches cleared | open | |
| 4 | Consumer check | Real form submission arrives in both inboxes | open | |
| 5 | Consumer check | Footer and contact page show new number on mobile and desktop | open | |
| 6 | Breadth | Links, spelling, layout at both widths, no console errors | open | |
| 7 | Cleanup | Test submissions deleted, one labelled demo kept | open | |

State is one of: open, verified, cancelled-by-user, blocked.
Blocked lines name the blocker and who or what clears it.

## Notes
- Assumptions made, and whether the user confirmed them
- Anything found out of scope (reported, not acted on)
```

## How to fill it

- One outcome per line. "Fix the form and update the number" is two lines.
- The rows above are from a website job. For a family trip they might be "four seats together on the 10.00 train" (outcome), "tickets on both parents' phones" (destination) and "the booking opens in the rail app with the right names and date" (consumer check).
- Destinations get their own lines. A correct change in a staging copy hasn't reached the destination.
- Each outcome gets at least one consumer-path check. Write it as the action the user would take and what they would see.
- Add a breadth line for the artifact type. See consumer-path-checks.md.
- Add a cleanup line whenever you will create test data.
- Evidence is a pointer to something a reader can check, such as a command and its output, a read-back, a URL with what it showed, or a screenshot.

## Final report shape

```text
State: incomplete. 6 of 7 verified, 1 blocked.

Verified
- Form sends to both sales inboxes. Real submission at 14:02 arrived in both (message IDs in the tracker).
- Old number gone. Site search and a rendered-text crawl of 42 pages found 0 matches.
- ...

Not done
- Mobile check of the contact page. Blocked because the staging password expired. Needs a new password from the owner.

Needs you
- Confirm whether the second sales inbox should also get spam-flagged entries.

Left in place
- One demo submission labelled "DEMO - delete me" in the form entries.
```

Rules for the report.

- The first line states the real overall state.
- "Not done" is its own section, even when it is empty ("Not done. Nothing.").
- Times, dates and counts come from tool output in this turn.
- Status of anything live (a deploy, the ticket, a job queue) is re-read at the moment of writing.
