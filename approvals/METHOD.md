# How the review counts were calculated

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [English](README.md) · [فارسی](README.fa.md) · [العربية](README.ar.md) · [Version 1.0.0](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/approval-workload-v1.0.0)

## Scope

I used all four retail result files in the [pinned June 2025 archive](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final) for [τ²-bench](https://arxiv.org/abs/2506.07982). Each contains 114 simulated tasks with four runs per task, using GPT-4.1 as the user simulator. Agent names and versions are in [sources.json](sources.json). The mini filename includes “base” and the others include “default”. Treat them as archived configurations. This comparison cannot isolate a model effect.

The question, scope and GPT-4.1 example were chosen before computing counts. The breakdown by action type and the two-configuration comparison were follow-up observations. The same tasks recur across trials and configurations. These are counts of recorded runs, with no attempt to estimate real traffic, staffing levels or model rankings.

## What counts as a request?

Read assistant tool calls in message order, including all calls within a single message. Use six functions from the [retail tools](https://github.com/sierra-research/tau2-bench/blob/9daa383b5fe51615248e320759c86a9e100ba5fa/src/tau2/domains/retail/tools.py). Each call counts once even if it fails or affects several items. A lookup, profile edit or transfer to a person is outside the definition. A proposal described in text without a tool call is also outside it.

| Code | Tool |
| --- | --- |
| cancel | cancel_pending_order |
| exchange | exchange_delivered_order_items |
| return | return_delivered_order_items |
| address | modify_pending_order_address |
| items | modify_pending_order_items |
| payment | modify_pending_order_payment |

The [benchmark policy](https://github.com/sierra-research/tau2-bench/blob/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/domains/retail/policy.md) includes customer confirmation. An internal reviewer is an extra hypothetical step for a buyer. The study does not judge compliance, consent, settlement or the validity of any call.

Each [run](runs.csv) contains agent, trial (original plus one), case (original numeric task ID plus one, padded to three digits), original binary score and requests. Within each run replace literal order identifiers by consecutive numbers starting at one in first-seen order. They reset at the next run. All 2,757 requests had an order identifier. The checker stops if one is missing. No customer fields or transcripts are needed for the summary.

An empty request field counts as a run with zero changes. For each nonempty field, count one active conversation, distinct order numbers, distinct order-and-action codes and all entries including repeats. Add these counts across the selected rows. Each summary has six action counts as well. In [summary.csv](summary.csv), choose exactly one trial selection and one score selection per configuration to avoid adding subtotals twice.

For GPT-4.1 the four trial request totals are 171, 179, 175 and 171. The 197 requests in unsuccessful runs are 28.3% of all 696. Under a fixed 60 seconds per review the difference between 696 and 403 reviews is 293 minutes. The calculator uses checks multiplied by seconds per check divided by 60. It allows quarter-minute increments. Changing the unit could change the real time per review. Adding a person could also change which requests occur.

## Reproduce the results

Extract the [full ZIP](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/approval-workload-v1.0.0/Samadi-Approval-Workload-1.0.zip) and use Python 3.10 or later. No installation or network is needed for the included rows.

```sh
python3 -B workload.py > reproduced.csv
python3 -B -m unittest -v test_workload
python3 -B workload.py --input example.csv
```

Compare reproduced.csv with [summary.csv](summary.csv). To start with raw simulations, obtain the four files listed in [sources.json](sources.json) from Sierra Research and keep their original names in a local directory. Run the following and compare the output with [runs.csv](runs.csv).

```sh
python3 -B workload.py --archive /path/to/retail-files > recoded.csv
```

For a private trial, follow [example.csv](example.csv). Supply a complete UTF-8 table with header `agent,trial,case,pass,requests`. Use a short anonymous agent and case code starting with a Latin letter, a positive integer trial and a score of 0 or 1. Each combination of agent, trial and case must be unique. For the requests column, record each order ordinal, a dot and the action code from the table. Separate requests with a vertical bar. Keep the final comma for a run without requests. Exclude real order numbers, customer details and message text. An analyst must check completeness. No file format can detect a run omitted from your own export.

The separate [HTML calculator](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/approval-workload-v1.0.0/Samadi-Approval-Workload.html) uses only the archived summary. It works offline and allows no file uploads. The footer links open external references if followed.

## Credit and limits

Cite Ahmadreza Samadi (2026) for this workload calculation and Barres and colleagues for the benchmark. [BibTeX](citation.bib) · [RIS](citation.ris) · [CFF](CITATION.cff) · [Sierra Research license](Sierra-LICENSE.txt) · [Font licenses](OFL.txt). The derived rows are based on the Sierra Research source files. Analysis, code and translations used AI assistance. No independent review or endorsement is recorded.
