# Building a voice bank

A voice bank is a file of real things a person wrote, grouped by kind, that the agent reads before writing as them. Samples beat descriptions. "Friendly and direct" gets you the model's idea of friendly and direct, which is the generic voice you're trying to avoid. Real samples carry the things a description can't, like how long their sentences run, how they open, how they ask and how they sign off.

## What to collect

- Writing the person did themselves, before they drafted with AI if possible. Older sent mail is ideal. Anything an AI drafted, even if they edited it, teaches the model its own habits back.
- Separate sets per kind of writing, since people write differently in each. Typical sets are client and customer replies, first contact and outreach, staff and team messages, chat messages to the agent, and public posts.
- Eight to fifteen samples per set, on different topics. The agent will load five to eight at a time. More than that adds little.
- Short and long examples, a reply that says no, one that asks for money, one that apologises. Range matters more than volume.
- For a brand voice, use the brand's best published pages that a person wrote, kept as their own set.

## How to collect it with an agent

1. Ask the agent to search the person's sent mail or documents for messages they wrote themselves, oldest first, skipping anything with signs of AI drafting, forwards and one-line replies.
2. Have it propose a shortlist per set, each sample tagged with its kind and topic, and show it to the person. They remove anything that doesn't sound like them or that they wouldn't want reused.
3. Strip what shouldn't travel. Remove other people's personal details, prices, account numbers and anything confidential. Replace names with placeholders if the file will be shared. Keep the shape of the message intact.
4. Save the set in one file in the writing skill, each sample wrapped in a tag so the model keeps samples separate from the task.

```
<example kind="client reply" topic="quote follow-up">
Hi Jordan, ...
</example>
```

## House style file

Next to the voice bank, keep a short list of the person's fixed rules. Ask them one question at a time for anything you can't read off the samples.

- Spelling variant (UK, US, Australian) and date format.
- Punctuation they never use, such as em dashes, semicolons, colons inside sentences or exclamation marks in formal mail.
- Words and phrases they hate, and ones they use a lot.
- How they greet and sign off by channel.
- Formatting limits, such as no bold in email or no headings in chat.
- Anything a past correction taught you ("never call customers 'folks'").

Put the mechanical rules where the lint can enforce them. Punctuation bans map to the `--ban-dashes`, `--ban-colons`, `--ban-semicolons` and `--ban-exclamations` flags, and banned words go in a words file passed with `--words-file`.

## Using it

- Pick samples of the same kind as the piece, on different topics from it. Topic-matched samples narrow the style and tempt the model to copy content.
- Tell the model to match patterns and never reuse words, facts or topics from the samples.
- If the writer's samples break a generic rule (they use dashes, they write long sentences), the samples win.
- Old samples carry old facts. Never reuse a price, client, place or claim from a sample.

## Keeping it current

- Add a sample whenever the person rewrites one of the agent's drafts by hand. Their edit is the best evidence of what the agent got wrong.
- Every few months, compare a handful of the agent's recent pieces against the bank and note which tells crept back in. Fix the skill or the house style file, then retire samples that no longer sound like the person.
