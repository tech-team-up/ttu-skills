# Consumer-path checks

The consumer is whoever uses the result next. That might be a person on a phone, a customer in a logged-out browser, another program that reads the file, or a scheduled job that runs tomorrow. Verification counts when it goes through their path.

## Quality dimensions by artifact type

Run a cheap check on every dimension, including the ones nobody mentioned. Most take a minute.

- Web page or UI. Content correct in the visible section, layout at desktop and mobile widths, light and dark themes where both exist, links, forms submitting end to end, images loading, console errors, keyboard access, caches cleared.
- Document or article. Facts against sources, every cited number present on the cited page, structure, formatting, links, tone, completeness against the brief, spelling.
- Data export or spreadsheet. Values, schema and types, row counts against the source, unknowns kept blank and never zero, encoding, freshness, formulas, the reader can open it.
- Code change. The original failing case, tests that were seen failing before the fix, other callers of the changed path, error paths, performance under realistic load, security, the running revision in production.
- Email or message. The final version read back from the outbox or sent folder, recipients, attachments present and opening, links, the thread it belongs to.
- Video or audio. Content, pacing, loudness, legibility of on-screen text, encode quality against the source, sync, no blank or flashing frames.
- Integration or automation. A real event travels end to end, failures are reported somewhere a person reads, retries don't duplicate, the job runs from the scheduler and not only by hand.
- Migration or import. Counts per table and per entity from both sides, a sample of real records opened as the user opens them, references (file URLs, IDs) in the format the destination expects, configuration that lived on the old system rebuilt on the new one.
- Booking, order or appointment. Right person, date, time zone, place, quantity and price, a confirmation from the provider, how to cancel and by when, what to bring.
- Advice, research or a plan. It answers the question asked, the sources were opened, assumptions are stated, it fits the person's budget, health, place and dates, and they can take the first step.
- Physical work or an event. Seen in photos or by someone on site, measured against what was asked, safe to use, and whoever uses it next has the keys or instructions.

## Consumer-path checks

- Use the user's entry point. If they run a CLI, run that CLI. If they open a page, open that page. A bespoke script that calls the same function skips the routing, permissions and config the real path goes through.
- Use their identity. Logged out for public pages, their role for app features, their account for integrations.
- Use their data. The record they reported, the input that failed, the largest or most customised instance.
- Find every place the capability can live. A default file and a folder of alternates, an environment variable and a config key, a role permission and a per-item override. Setup often fills one place while the consumer reads another.
- A green probe plus a red user report means the probe is reading a different path. Trust the report and find the path.
- For shared lists and rules (allowlists, blocklists, routing tables), find every module that reads the list. Some read the raw list and bypass the helper you changed.
- Ask what the user's next command would print if this worked, and run it.

## Read-back patterns

Read back from the store that owns the data. A cache, a search index or your own earlier write response is a different source.

- Page copy. Purge the caches the page passes through with their own purge controls, load the normal public URL, extract the text of the target section, then assert the new sentence is present and the superseded one is absent there.
- CMS or API update that returns "no change". Treat it as ambiguous and read the stored value.
- Spreadsheet. Read the exact ranges back unformatted and compare typed values, since formatted reads can show 50 for 50.0 and raise a false mismatch.
- Bulk or async operations. Count the objects that exist afterwards and diff against intent, per item. An aggregate success count can hide one item that never changed.
- Deploys. Read the running revision from the service itself, then exercise the feature. A health check proves the service is up and says nothing about the feature.
- Settings. Read the value from the running process. Many processes read config once at start-up.

## Screenshots and timing

- When a user sends a screenshot of a fault you've fixed, compare its capture time with the deploy and cache-clear times. Then reload on their path (same width, same login state, same scroll position) and look. Report both facts.
- If the live check still shows the fault, the fix is incomplete. The usual cause is another cache layer or another template rendering the same block.

## Tests that can fail

- Watch every new test fail on the old code at least once.
- An async check that isn't awaited is always truthy. Await the predicate.
- For a timing fault, drive the trigger directly. Many clean runs only show the race didn't happen.
- For a performance fix, reproduce the slow baseline on the same harness first. A fast run where the old code was also fast proves nothing.
