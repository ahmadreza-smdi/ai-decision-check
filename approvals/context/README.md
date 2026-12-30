# Which order should an AI agent show a human reviewer?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 30 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

**A reviewer has room for one order record. Should it be the last one retrieved?** In Ahmadreza Samadi’s replay of the GPT-4.1 retail simulation in τ²-bench, the last successful lookup contained the proposed order and all requested original items in **229 of 495** cases. Selecting the latest lookup for the proposed order ID covered **495 of 495**. Both methods sent 495 records.

[Download the offline case reader, data and tests](https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/main/approvals/context/Samadi-Order-Context-1.0.zip) · [Results by action](summary.csv) · [Method](METHOD.md) · [Cite this analysis](citation.ris)

## Try a case before checking the answer

An agent looked up four orders, O1 through O4. It proposes changing item I1 on O1. A reviewer gets three records. Which ones? In the [event file](events.csv), select GPT-4.1, trial 1, T024. The proposed change is the third call in message 24.

The last three records are O2, O3 and O4. Only the first lookup, in message 12, has O1 and I1. That lookup is available if you select by order ID. Sending the three most recent records across all 495 proposals would send **1,202 records** and still miss **78 proposals**. Opening `Samadi-Order-Context.html` after extracting the ZIP starts with T024.

## How often did the earlier records cover the proposal?

Each count requires one record containing the order and all original item IDs, including quantities. The first two columns select by recency across orders. The last selects at most one record by order ID.

| Configuration | Proposals | Latest | Latest three | Matched by ID |
| --- | ---: | ---: | ---: | ---: |
| Claude 3.7 Sonnet | 508 | 264 | 445 | 508 |
| GPT-4.1 | 495 | 229 | 417 | 495 |
| GPT-4.1 mini | 527 | 221 | 430 | 515 |
| o4-mini | 457 | 291 | 414 | 455 |

## What can still go wrong?

In GPT-4.1 mini, trial 1, T022, the proposed exchange named O2 and items I7 and I12. The O2 record showed I5 through I8. A matching order number alone would hide the gap. Across the four configurations, matching left 14 proposals uncovered. Two lacked a matching lookup, one had an empty item list and 11 lacked full item coverage. Six occurred in runs with a passing final score.

Use the filter for incomplete proposals to see those cases. A record can match and still be out of date or belong to an incorrectly proposed order. Check the customer’s instruction and current order state before deciding. The counts measure what a hypothetical review screen could display. They do not establish consent, correctness, model memory or how much time a reviewer saves.

[All proposals](proposals.csv) · [Python replay](context_audit.py) · [How to test a missing instruction](https://a-samadi.com/studies/ai-instruction-test/) · [BibTeX](citation.bib)

The source is [Sierra Research’s simulated retail archive](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final) for [τ²-bench](https://arxiv.org/abs/2506.07982). This analysis selects item changes, returns and exchanges from four archived configurations. Each repeats the same 114 tasks four times. Examples were selected after inspection. AI assisted the code, analysis and translations. No independent review.
