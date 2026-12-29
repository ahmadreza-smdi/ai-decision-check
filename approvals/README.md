# How many human reviews would an AI order workflow need?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

A buyer budgets a minute to check each conversation that asks for an order change. What if the team has to review every individual request? In one archived GPT-4.1 simulation, **403 conversations contained 696 requests**. At the same minute per check, the gap is **4 hours and 53 minutes**.

[Download the offline review calculator](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/approval-workload-v1.0.0/Samadi-Approval-Workload.html) · [All results](summary.csv) · [Reproduce the study](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/approval-workload-v1.0.0/Samadi-Approval-Workload-1.0.zip)

## Follow one conversation

Find GPT-4.1, trial 1, case **T031** in the [coded runs](runs.csv). The agent requested an exchange and a return on the first order, a cancellation on the second and a return on the third. How many records should the reviewer receive?

| Review unit | T031 | All 456 GPT-4.1 runs |
| --- | ---: | ---: |
| Conversation containing a change request | 1 | 403 |
| Distinct order within that conversation | 3 | 590 |
| Distinct combination of order and action type | 4 | 663 |
| Individual change request | 4 | 696 |

The gap of 293 consists of 187 additional orders, 73 additional action types on the same orders and 33 further requests of an already seen type. A repeated action type can involve a different item. None of these counts establishes duplication or consent.

## What if the supplier only shows successful runs?

**197 requests disappear from the GPT-4.1 estimate.** Its 338 successful runs account for 499 requests. Its 118 other runs account for 197. A reviewer handling requests before the final outcome is known could still see them.

| Archived retail configuration | Runs scoring 1 of 456 | Requests on passes | Requests on failures | All requests |
| --- | ---: | ---: | ---: | ---: |
| Claude 3.7 Sonnet | 359 | 533 | 184 | 717 |
| GPT-4.1 | 338 | 499 | 197 | 696 |
| GPT-4.1 mini | 301 | 457 | 264 | 721 |
| o4-mini | 326 | 463 | 160 | 623 |

One comparison changes direction. On passes alone GPT-4.1 mini has 42 fewer requests than GPT-4.1. Across all runs it has 25 more. The pass groups differ in size and task mix. This is a workload illustration. A lower total could also mean the agent left work undone.

## Try it at your desk

1. Download the HTML calculator and open it locally. Leave all four trials selected. Switch between all runs and passes.
2. Enter a review time that fits your team. The starting minute is hypothetical. The same time applies to each unit so you can isolate the counting choice.
3. Ask the supplier for a complete trial log including failures, then use the [local CSV checker](workload.py) and [fictional example](example.csv). Measure actual handling time before planning staff capacity.

This AI agent review workload study uses **1,824 simulated runs** across four configurations of the [June 2025 τ²-bench archive](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final), with 114 tasks repeated four times per configuration. An order change is an attempted tool call. It may never take effect. Keep all required authorizations. The replay cannot measure actual review time or how human intervention would change later requests.

[Method and limits](METHOD.md) · [Benchmark paper](https://arxiv.org/abs/2506.07982) · [Version 1.0.0](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/approval-workload-v1.0.0) · [RIS](citation.ris) · [BibTeX](citation.bib)

Sierra Research provided the benchmark. Ahmadreza Samadi prepared the workload analysis with AI assistance. No independent review or endorsement is recorded.
