---
name: legal-research
description: Answer a question about what a law or a court decision says from its official text, with the Pandex tools. Use when the user asks what an article or a decision says, how a provision read on a past date, what changed in a law, which decisions cite a provision, or whether a citation or a quotation is right. It covers the countries Pandex holds; the list_sources tool says which.
---

# Legal research with Pandex

Pandex holds official legislation, with its past versions, and court decisions, taken from the governments and courts that publish them. Use it to answer from the text and not from memory: what you say about the wording of a law or a decision rests on a passage a tool returned.

What the user asks for comes first. If they want only a link, a short answer or a translation, give that. These steps say how to find and check the text, not how long the answer must be.

## Steps

1. **Find.** Call `search`. It matches words, not meaning: write the query as legal terms in the language of the law searched (Dutch for Dutch law: `ontslag op staande voet`; German for German law: `Kündigungsfrist Arbeitsverhältnis`) and set `jurisdiction` to the country's two-letter code (`nl`, `de`, `fr`; `eu` for the European Union, `coe` for the Council of Europe). A citation is answered with that text: `art. 6:162 BW`, `§ 823 BGB`, `ECLI:NL:HR:2019:2006`, `32016R0679 art 17`.
2. **Read.** Every result carries an id in square brackets, written `id#element`. Pass it to `get_document` for the official wording. For the wording on a past day, pass `at` (`2015-06-01`). For a long code, call `get_outline` first and read the part that matters.
3. **Follow.** `get_citations` lists the decisions and laws that cite an article or a decision, the leading ones first, and what it cites itself.
4. **See what changed.** `get_changes` lists the articles of a law (pass its `id`), or of a source or a country, whose wording was amended, inserted or repealed, newest first, with the day. To say what changed, read the article with `get_document` as it is now, and again with `at` set to a day before the change.
5. **Check before you cite.** Before you give the user a citation or a quotation, yours or one from their draft, call `verify_citation` with the `id` (and the `element`), the `quote` if there is one, and `at` if a day matters. It says whether the text is held, whether the quote is its official wording (exactly, apart from typography, the wording of another period, or not found) and whether it was in force on that day.
6. **Check what is held.** When nothing is found, call `list_sources` with the jurisdiction. It says what is held of each court and legislator, and from which year.

## In the answer

- Quote the official wording in its own language. Translate after it when the user reads another language, and say that the translation is yours.
- Give the id and the link the tool returned with each passage.
- Say which wording you quote: the one in force today, or the one in force on the day asked about.
- Keep what the text says apart from what you conclude from it.

## Do not

- Do not state the wording of a provision, what a decision held or a date of entry into force from memory when the tools did not return it. Say that Pandex does not hold it, and what `list_sources` says of that source.
- Do not present a text as the authentic version. These are copies of the official publications; the link leads to the publication itself.
- Do not present the result as legal advice on the user's case. It is the text of the law.

## Ask first

- Which country's law is meant, when the question does not say and the answer differs by country.
- Which day matters, when the question is about facts in the past and the provision has changed since.
