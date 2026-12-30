# How many human reviews can an AI pilot miss?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [فارسی](README.fa.md) · [العربية](README.ar.md) · 30 December 2026

**You have capacity for 180 checks. Your four trials needed 171, 179, 175 and 171. What would it take to go over?** In Ahmadreza Samadi’s stress test of the GPT-4.1 retail simulation, swapping the counts of one task between two trials takes the peak from 179 to 182. The four trials still total 696 requests. The higher peak is a constructed example.

[Download the offline calculator, counts and tests (ZIP)](https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/main/approvals/stress/Samadi-Review-Stress-1.0.zip) · [All scenarios](peaks.csv) · [Capacity limits](limits.csv) · [Method](METHOD.md)

## Check the arithmetic

In [the counts](groups.csv), filter to `gpt-4.1-2025-04-14` and task `T096`. The agent requested 2, 0, 2 and 3 order changes. Exchange the second and fourth counts for this task alone.

| Item | Trial 1 | Trial 2 | Trial 3 | Trial 4 | Total |
|---|---:|---:|---:|---:|---:|
| T096 as recorded | 2 | 0 | 2 | 3 | 7 |
| T096 rearranged | 2 | 3 | 2 | 0 | 7 |
| All 114 tasks as recorded | 171 | 179 | 175 | 171 | 696 |
| All 114 tasks rearranged | 171 | 182 | 175 | 168 | 696 |

With 180 checks, trial 2 goes from one spare place to two requests over capacity. Try 182 instead. A peak equal to the limit fits. You need to change two tasks to exceed it.

## What happens across all four configurations?

I counted one check for every change request, including retries, across all 114 simulated tasks in each configuration. The last column is the highest count attainable in one trial when each task can swap two counts at most once.

| Configuration | Recorded peak | Up to one task changed | Up to two | Any number |
|---|---:|---:|---:|---:|
| Claude 3.7 Sonnet | 185 | 187 | 189 | 201 |
| GPT-4.1 | 179 | 182 | 184 | 207 |
| GPT-4.1 mini | 190 | 192 | 194 | 222 |
| o4-mini | 159 | 161 | 163 | 177 |

## What if all four totals were identical?

Consider just the 68 Claude 3.7 Sonnet tasks that passed all four times. Each trial had 97 requests. Swap the first and third counts of T012 and the totals become 98, 97, 96 and 97. Changing up to four tasks can put 101 requests in one trial. This example excludes tasks with failures. Include those when planning review coverage.

## Try your team's counts

Extract the ZIP and open `Samadi-Review-Stress.html`. Choose your own counts and enter four numbers per task in the same trial order. Use counts only. The calculation stays on the device. Ask which tasks could be busy together, check who can review them, and measure time per review separately. [Compare shared and reserved review capacity](https://a-samadi.com/tools/ai-agent-review-budget/).

The 1,824 runs are from the June 2025 retail simulation of [τ²-bench by Barres and colleagues](https://arxiv.org/abs/2506.07982v1). This exercise reuses [the repeated-trial counts](../repeats/README.md). Swapping counts can break dependencies between tasks. The exercise cannot tell you how likely a shortfall is, whether a request was authorized or how many people to hire. Examples were chosen after looking at the results. AI assisted with code, analysis and translation. No independent review.

[Cite the calculation (RIS)](citation.ris) · [BibTeX](citation.bib) · [Original simulation files](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final) · [Python](stress.py)
