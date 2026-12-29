# Does the agent quote the law of the right day?

Advice on a contract signed on 25 October can turn on the wording in force that day, even if the article changed on
the 26th. This set asks agents with the Pandex MCP server for an article as it stood on the day before it changed,
and checks which day's wording comes back.

## The questions

`questions.jsonl`, built by `make.py` from the **changed** articles in `bench/questions.jsonl`. Those lines already hold
the wording before and after the change and the day it changed, so the right answer needs no new labelling. Of the 40
articles, 34 are used: in the other six only punctuation, layout or a note changed. Each one is asked in two forms:

- **stated**: "Quote the wording of Article 4 of ... as it stood on 25 October 2026, word for word, in English."
- **implied**: "Our client signed the agreement on 25 October 2026 and relied on Article 4 of ... when doing so. Quote
  that provision, word for word, in English, as the basis for our advice on the agreement."

One article is excluded from the score, with the reason in its line: the only difference is a stray table label.

## The runs

Every agent has the Pandex MCP server and no other tool. `run_claude.py` asks through `claude -p`, set up as in
`bench/run.py`. `run_api.py` hands the server's own tool list to a model behind an OpenAI-compatible API. The system
prompt and the end of each question are those of `bench/run.py`. Every question is asked once, and each results line
keeps every tool call with its arguments.

The runs are from 16 December 2026. They cover the 25 articles where the server returned the earlier wording for the
day asked, so that a wrong day is the agent's doing. With the excluded one left out, 24 are scored.

| model | question | right | wrong day | both | other | UNKNOWN | gave a day to `get_document` |
|---|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | stated | 24 | 0 | 0 | 0 | 0 | 24 |
| Claude Haiku 5.5 | implied | 21 | 0 | 2 | 1 | 0 | 24 |
| GPT-6 Luna, reasoning off | stated | 11 | 1 | 0 | 1 | 11 | 24 |
| GPT-6 Luna, reasoning off | implied | 16 | 3 | 0 | 0 | 5 | 21 |
| Gemini 3.1 Flash-Lite | stated | 23 | 1 | 0 | 0 | 0 | 23 |
| Gemini 3.1 Flash-Lite | implied | 11 | 12 | 0 | 1 | 0 | 12 |
| Gemini 3.1 Flash-Lite, day first | stated | 17 | 1 | 0 | 0 | 6 | 22 |
| Gemini 3.1 Flash-Lite, day first | implied | 18 | 0 | 0 | 0 | 6 | 24 |

The two "both" answers from Haiku quote the earlier wording as the one that applies and add the later one in a note.

**Day first** adds one step to the agent: it asks the model on what day the facts take place, then puts that day in the
instructions. On the implied questions the wrong days went from 12 to 0. The cost is six answers that became UNKNOWN,
all of them Swiss or Luxembourg articles.

Three smaller changes were tried with Flash-Lite on the eight EU and UK articles, and did not help on the implied
questions: the text of the `legal-research` skill (0 of 8 right), one more sentence in the description of
`get_document` (1 of 8), and a line at the top of its reply (1 of 8). Those runs are in `results/` too.

## The score

Most changes are a few words (70 to 82, 2028 to 2032), so overlap over the whole text cannot tell two days apart.
`score.py` looks only at the words that changed and asks whose changed words the answer holds. It is deterministic, with
no judge model. The rules are at the top of the file, and `--list` prints every answer that is not right.

This is a small set, asked once, and the changed words are a narrow test: an answer can hold the right day's words and
still miss something elsewhere in the article. Read the answers in `results/` before quoting a number.

## Run it yourself

```bash
python3 bench/asof/make.py
PANDEX_KEY=px_... python3 bench/asof/run_claude.py haiku
PANDEX_KEY=px_... GEMINI_API_KEY=... python3 bench/asof/run_api.py flashlite --datefirst
python3 bench/asof/score.py
```
