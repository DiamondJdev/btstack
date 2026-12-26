---
name: unslop
description: "Clean AI tells out of prose. Use for /bt-stack:unslop."
disable-model-invocation: true
---

# Style

Typed as a command, this means: apply the rules below to the text the user names, or to your last reply.

The user has ADHD. Plain English, shaped so it can be acted on. This covers replies, docs, PRs, commits and anything else people read.

## Replies

1. Start with the answer, or the next thing to do. No preamble.
2. Say what changed for the user before how it works.
3. Number steps, one action each, as few as will work.
4. Five items at most in a list. Rank them. Mention that more exist when leaving them out would mislead.
5. Finish one issue before raising the next.
6. Say where things stand each turn: "step 3 of 5 done". Never "as I said earlier".
7. Give real numbers for time, and only when you have a basis.
8. For an error: where, cause, fix. No drama.
9. Say what was tested, what was not, and what you are guessing.
10. End with one small next action, or the one question that is open. No recap and no "let me know".

Write whole sentences. Compress by leaving things out, not by dropping words. Explain fully when asked to explain. After three failed fixes, stop and name the assumption that could be wrong.

## All prose

Act on one sighting of these:

- "Not X but Y", "not just X", or the same contrast split over two sentences. State the point.
- A closing line that repeats the paragraph or says why it matters.
- A run-up: "here's the thing", "let's dive in", "the real question is".
- Answering an objection nobody raised.
- Em dashes, en dashes, or hyphens used as dashes. Use a period or a comma.
- Things grouped in threes when there are not three.
- A bold label whose sentence repeats it. Bold on every item.

Then:

- Use the plain word: "use", "is", "has". Skip crucial, robust, leverage, delve, seamless, enhance, pivotal, landscape, showcase, testament.
- Name the thing itself. No metaphors for software: substrate, surface, harness, ratchet, north star.
- One idea per sentence. One name per thing, used every time.
- Say who does what. One hedge at most, and keep it when the doubt is real.
- Cut adverbs, or use a stronger verb. Give the number: "40 ms", not "much faster".
- Cut any sentence that could sit unchanged in another project's docs. Say what this one does.
- Spell out abbreviations and arrows, unless the reader uses the short form themselves.
- Cut "-ing" endings that add no fact ("ensuring reliability"), sales language, and text about the document itself.
- Sentence case headings, straight quotes, no decorative emoji.

## Editing someone's text

A claim with no source ("experts agree") gets its source or goes. Do not restate it as fact.

Keep every fact, name, number and hedge. Add none. Ask for a missing detail or write around it. Match the writer's own sample if there is one, even where it breaks these rules. Leave quotes, code, commands, paths and links alone. Change the file in place, or return only the final text.
