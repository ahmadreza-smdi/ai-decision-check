# What does an AI agent audit miss if it only checks failed tasks?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

In 1,824 simulated retail runs, **236 had at least one error reply to an order change. Of those, 131 passed the task**. A team looking only at failures would skip 55.5% of the runs with such a flag. This tells you where to look. A flag can accompany a correct refusal or a later correction.

[Download the offline reader](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/tool-errors-v1.0.0/Samadi-Tool-Errors.html) · [Full study ZIP](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/tool-errors-v1.0.0/Samadi-Tool-Errors-1.0.zip) · [Coded runs](runs.csv) · [Reproduce the counts](METHOD.md)

## Two passes, different reasons to look again

Open the reader and choose Claude 3.7 Sonnet, round 1. The numbers below are message positions in the original [τ²-bench](https://arxiv.org/abs/2506.07982) simulations.

| Passing case | First order change | Next order change | Question for the team |
| --- | --- | --- | --- |
| T014 | Return, reply 18 flagged an error | Return on the same order with different inputs, reply 20 unflagged | What changed between requests? |
| T028 | Exchange, reply 20 unflagged | Return on the same order, reply 24 flagged an error | How did the assistant explain the final reply? |

T028 has no further order change. The score alone cannot explain whether the last request was needed. Review the underlying interaction before deciding.

## How many passing runs had an error?

| Final score | All runs | Requested an order change | Had at least one flagged reply |
| --- | ---: | ---: | ---: |
| Pass | 1,324 | 1,177 | 131 |
| Fail | 500 | 430 | 105 |
| Total | 1,824 | 1,607 | 236 |

**131 of 1,324 passing runs (9.9%)** had an error on an order change. Among passes that requested a change, the fraction was **131 of 1,177 (11.1%)**. These answer different questions from the share a failure-only review would miss.

The four archived configurations repeat the same 114 tasks four times each. Their passing runs with a flag numbered 21 of 359 for Claude 3.7 Sonnet, 27 of 338 for GPT-4.1, 66 of 301 for GPT-4.1 mini and 17 of 326 for o4-mini. See [all rounds and denominators](results.csv). Treat these as descriptions of the June 2025 archive. They do not rank current models.

## One change to a supplier review

Ask for a run ID, final score, request and reply IDs, and the tool's error flag. Separate runs with no order change. Inspect both passing and failing runs with a flag. For a passing case, check what the customer requested and what the assistant said after the error. A later reply without a flag cannot establish that the order was fixed.

The [earlier analysis](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/approval-workload-v1.0.0) counted 2,757 change requests. Here, 280 replies carried an error flag. In 84 of those instances a later request of the same type on the same order had an unflagged reply. None met that rule with identical arguments. Several errors may point to a single later request.

These are simulations. The six types cover cancellation, return, exchange and changes to items, payment or address. Lookups and profile edits are excluded. This study measures neither harm nor real customer outcomes. Prepared with AI assistance, without independent review.

[Source archive](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final) · [Method and definitions](METHOD.md) · [Cite this analysis](CITATION.cff) · [RIS](citation.ris) · [BibTeX](citation.bib)
