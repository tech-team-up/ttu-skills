# Memory routing

Examples of facts an agent comes across, where each belongs, and how to word it. Names are invented.

## Where it goes

- "Jordan prefers a call to an email for anything urgent." User profile.
- "Jordan decided the business no longer takes orders under 10 units." Strategy notes or the ordering skill, as a rule with its reason. The profile can hold a one-line pointer if it shapes many jobs.
- "The booking app caches its timetable for an hour, so changes show late." The cache fact goes in memory as one line. The steps to force a refresh go in the booking app skill.
- "The accounting login is in the vault item called Accounts (bookkeeping)." Memory. The item name only.
- "The shared inbox is the team address on the business's own domain." Memory.
- "The export API returns at most 100 rows and needs the cursor from the last page." The skill for that system. A pointer in memory only if many unrelated jobs touch it.
- "Draft 3 of the spring newsletter is waiting on photos." Task record.
- "Last week's revenue was up." Nowhere. Re-read the source when it is asked for.
- "The owner said twice that reports should lead with the answer." Standing rules, since it applies to all work.

## Wording

- Weak. "IMPORTANT!!! Always check the vault first." Strong. "Credentials for supplier portals are in the vault's Suppliers collection, one item per portal."
- Weak. "Remember the server is slow." Strong. "Exports from the accounting system take about 10 minutes. Long exports are run in the background."
- Weak. "Jordan doesn't like long stuff." Strong. "Jordan prefers replies of a few lines, with the outcome first."
- Weak. "Fixed the login issue today." Strong, if anything is kept. "The booking site's admin sign-in sends a code to the owner's phone, so start it only when they can enter it in the live view."
- Weak. Three entries about the same mailbox added on different days. Strong. One entry holding every unique detail, newest state kept where they differed.

## Tests before saving

- Would a session about an unrelated job need this line? If not, it belongs in a skill or task.
- Is there already an entry on this subject? Update it.
- Is it written as a fact about the world?
- Does it contain a secret value, a one-time code or a session token? Remove it.
- Will it be wrong in a month? If so, record where to check it, or don't keep it.
