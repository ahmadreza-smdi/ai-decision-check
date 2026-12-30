# Does an AI agent that passes four times need the same number of checks?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 30 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

**No.** In a retail simulation, GPT-4.1 passed all four trials on 60 of 114 tasks. On **7 of those 60**, the number of requests to change an order varied. This matters if you assign one human check to every request, including retries. The benchmark did not measure staff time or actual approvals.

[Download the offline calculator and data](https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/main/approvals/repeats/Samadi-Repeat-Review-1.0.zip) · [Task counts](groups.csv) · [Method](METHOD.md) · [Cite this analysis](citation.ris)

## Check a single task

Look up GPT-4.1, **T013**, in the [four-trial table](groups.csv). It passed each time. The agent requested a return in trial 2. In trials 1, 3 and 4 it submitted no order change. A review budget copied from trial 1 would be one check short in trial 2. A request alone does not establish that the return went through.

## How can 97 requests hide a shortage?

A second example emerged when comparing totals. In the Claude 3.7 Sonnet simulation, the same 68 tasks passed four times. Each trial had **97 change requests** across those tasks. Compare trials 1 and 2.

| Task | Trial 1 | Trial 2 | If each task keeps its own allowance |
| --- | ---: | ---: | --- |
| T014 | 2 | 1 | One spare check |
| T075 | 2 | 3 | One check short |
| Other 66 combined | 93 | 93 | No task changed |

If the reviewer can move the spare check to T075 in time, there is no shortfall. If the two tasks require different permissions, that transfer might be impossible. Ask which reviews can actually move between queues before using an overall total.

## What changes when the team reviews conversations?

Each cell counts tasks. The last two columns use all four-pass tasks. Repeated requests for the same order and action within one run count once in the fifth column. The last column counts at most one check per conversation containing any change request.

| Configuration | Passed all four | Varying request counts | After excluding all-zero tasks | Varying order-action counts | Varying conversation counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Claude 3.7 Sonnet | 68 | 6 | 6 of 61 | 2 | 0 |
| GPT-4.1 | 60 | 7 | 7 of 54 | 4 | 1 |
| GPT-4.1 mini | 44 | 9 | 9 of 38 | 6 | 2 |
| o4-mini | 52 | 8 | 8 of 46 | 5 | 2 |

[All pass counts](tiers.csv) · [Three review policies](summary.csv) · [All trial comparisons](capacity.csv)

## Try the test with your team

1. Unzip the download and open `Samadi-Repeat-Review.html` locally. Pick a review unit and two different trials. Select the 97-check example to see which tasks changed.
2. Enter four counts for one of your repeated tasks. Compare the smallest and largest observations. The 12 comparisons reuse the same four runs, so a shortfall count is not a forecast.
3. Before setting capacity, include failed runs, time the actual reviews and check which permissions a transfer requires. This example keeps only four-pass tasks to isolate one question. It does not recommend removing authorization steps.

Ahmadreza Samadi analyzed 1,824 simulated runs from the [June 2025 archive](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final) of [τ²-bench by Barres and colleagues](https://arxiv.org/abs/2506.07982). The [earlier study](https://github.com/ahmadreza-smdi/ai-decision-check/tree/approval-workload-v1.0.0/approvals/README.md) counts workload across conversations. This follow-up compares the same task across trials. AI assisted the analysis and translations. No independent review or endorsement is recorded.

[BibTeX](citation.bib) · [CFF](CITATION.cff) · [Reproduction code](repeat.py)
