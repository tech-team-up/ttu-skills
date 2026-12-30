# Evidence behind the method

Each rule in SKILL.md is here with what supports it. Studies and public guides come first, then what the maintainers found running the method in practice. Where a source is a vendor or a single organisation, that is said.

## What the maintainers found in practice

These come from comparing drafts written different ways, judged by readers first and several public detectors second, always with a known-human control from the same writer in the same run.

- Polish is the tell. A flat version written from a facts brief read as human. The same facts given "a touch more polish" (a punchy line, an emphatic "every time", a neat closer) read and scored as fully AI.
- Flat report register reads most human. Short declarative sentences saying what happened and what happens next scored best on every detector and read best to the people receiving them. Persuasive and explanatory prose did worst.
- Shape beats vocabulary. Model-written pieces that passed every banned-word and punctuation rule still scored as fully AI. Banned words are a floor.
- No prompting method reliably got long model-written emails or articles past the strongest detectors. Careful method, close imitation of the writer's typing, dictate-then-trim and structural edits all failed there. They did beat weaker detectors and read better.
- The writer's own words, lightly trimmed, passed, and a model rewrite of the same facts did not. This is a control showing detectors read authorship. It is not a route, since the point of the method is that the agent does the writing.
- Edited AI text keeps its signal. Patching the flagged sentences moved scores by a point or two. Writing again from the notes moved them a lot.
- Page-level scores on category pages, feature pages built from cards, and FAQ pages are noise. The extracted text is mostly fragments and grid lines, so a fresh human rewrite can score worse than the original. Judge those pages by reading.

## Tells and why models produce them

- Wikipedia editors keep the most complete field guide to AI writing, organised by content, language, style and formatting tells, with signs of human writing and a list of indicators that don't work. It notes the root cause (models regress to the mean and swap specific facts for generic praise) and warns against treating the signs as things to hide. https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
- Kobak and colleagues measured excess vocabulary in 15 million biomedical abstracts. After chat models arrived, hundreds of style words (delves, underscores, showcasing, crucial, potential) jumped far above their expected frequency, almost all verbs and adjectives. https://arxiv.org/abs/2406.07016
- Russell, Karpinska and Iyyer found that people who use LLMs heavily for writing catch AI articles almost perfectly by majority vote, and that paraphrasing and "humanising" didn't remove the signatures. Their clues were vocabulary, sentence structure (not only... but also, lists of three, low length variation), perfect grammar, lack of originality, over-explaining and cheerful summary endings. https://arxiv.org/abs/2501.15654
- Reinhart and colleagues showed instruction-tuned models write in a denser, more noun-heavy and more academic style than people, even when asked for fiction, and the gap persists as models grow. https://arxiv.org/abs/2410.16107
- Graphite compared human and model articles on the same topics and found thousands of model-specific tells that change between model versions. Models vary sentence length far less than people, avoid trade-offs, define things by contrast and flag importance. Human tells include first person, direct address, casual qualifiers, small anecdotes and far more exclamation marks and asides. Single-organisation study. https://graphite.io/research/ai-tells
- The ToneBench anti-slop guide judged thousands of drafts. The most common complaints were generic lines that fit any piece, repetition, contrast formulas, announcing transitions, staccato rhythm and invented details. It found that ban lists only move the problem to the nearest synonym and that sprinkled personality is still slop. https://github.com/louisfb01/ai-engineering-cheatsheets/blob/main/Anti_Slop_AI_Writing_Guide.md
- Open-source rewriting skills converge on the same top tells. The humanizer skill names contrast formulas, one-line closers, deep-sounding sayings, staged run-ups and arguing with no one. https://github.com/blader/humanizer and https://github.com/hardikpandya/stop-slop
- The antislop paper shows some slop patterns appear over a thousand times more often in model output than in human text, and recommends building your own slop list measured against human baselines. https://arxiv.org/abs/2510.15061

## How much to say

- The US Securities and Exchange Commission's Plain English Handbook says plain English doesn't mean deleting complex information. It means working out what the reader needs to make a decision before choosing words. In its preface Warren Buffett says he writes for his two sisters, who are intelligent and aren't experts in finance. https://www.sec.gov/pdf/handbook.pdf
- Paul Grice's account of conversation has two halves here. Say as much as is required, and no more than is required. https://plato.stanford.edu/entries/grice/
- Steven Pinker blames much bad explaining on the curse of knowledge, where a writer forgets that others don't know what they know. That's why a newcomer gets the idea explained. https://news.harvard.edu/gazette/story/2012/11/exorcising-the-curse-of-knowledge/
- Adams and colleagues found that people asked to improve something mostly add to it. Told that taking away was allowed, more of them did. https://www.nature.com/articles/s41586-021-03380-y
- Nielsen Norman Group's progressive disclosure shows the few things most people need and offers the rest on request. https://www.nngroup.com/articles/progressive-disclosure/
- The maintainers ran ten unlike jobs with and without this step, and a judge who didn't know which was which compared them. Facts the reader could do without fell from 19 to 4, and the judge found nothing needed had been left out. It preferred the version with the step in five pairs, the one without in four, and called one level. One small test.

## Voice from real samples

- Wang and colleagues tested style imitation across hundreds of real authors. Few-shot samples beat zero-shot clearly. Email is the easiest genre to imitate and informal posts the hardest. Gains flatten after about five samples. Samples chosen to match the topic of the new piece reduced style fidelity, so diverse samples work better. A real human-written opening raised the share of outputs judged human. https://arxiv.org/abs/2509.14543
- Anthropic's prompting guide recommends examples that are relevant and diverse, wrapped in tags so the model keeps them separate from the task. https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview
- Practitioners who write with AI at scale front-load the human input (key points, real examples, the writer's view) in the brief, give real samples of good work, and tell the model to copy patterns and never words. No controlled study found that a written style description beats real samples. Most successful setups use both.
- Dawkins and colleagues generated half a million social-media posts with open, closed and fine-tuned models. Detectors caught them when they had access to the generating model, and detection dropped sharply for fine-tuned models the detector had never seen. A human study agreed. Fine-tuning needs data, spend and engineering. https://arxiv.org/abs/2506.09975

## Detectors

- Detectors disagree widely on the same text and update silently, so before-and-after comparisons must run on the same day with a human control.
- They over-flag plain, simple and non-native writing. https://arxiv.org/abs/2304.02819
- AI polishing of human text (grammar tools, "improve this" passes) can create AI flags on writing a person drafted. https://aclanthology.org/2025.findings-acl.1303/
- Strong detectors catch most commercial humaniser output, and the tools that pass usually degrade the text. Character tricks, deliberate typos and synonym spinning are deceptive and do little against strong detectors.
- Even strong detectors miss model text that imitates a real author's samples some of the time, which is further evidence that real samples matter most. https://epoch.ai/data-insights/ai-detectors-false-negatives
- Search engines say they reward helpful content however it is produced and treat automation aimed at manipulating rankings as spam. There is no published "AI score" threshold for search. https://developers.google.com/search/blog/2023/02/google-search-and-ai-content

## How the rules map to the evidence

- Facts brief and no invented detail come from the regression-to-the-mean root cause, the generic-line and invented-detail complaints, and practitioners front-loading human input.
- Deciding how much to say comes from the plain English handbook, Grice and the finding that people fix things by adding.
- Writing fresh from notes comes from the finding that edited AI text keeps its signal.
- Real samples on different topics come from the imitation study and prompting guidance.
- Cutting the contrast formula is supported by every source, at every quality level.
- Uneven rhythm comes from sentence-length variance measurements and the uniformity finding.
- Having a view comes from the trade-off and stance findings.
- One rewrite then stop comes from span-level agreement and the uniformity finding.
- Detectors as an alarm comes from disagreement, false positives and the reader-first goal.
