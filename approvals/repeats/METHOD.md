# How to compare the work behind four successful trials

Ahmadreza Samadi · 30 December 2026 · Version 1.0.0

A repeated score can hide a change in the number of actions sent for review. A discussion of score variation in the τ²-bench repository (issue 540) prompted this separate workload question. The discussion does not assess or endorse this work.

## Input and eligibility

The [pinned June 2025 retail results](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final) come from [τ²-bench by Victor Barres, Honghua Dong, Soham Ray, Xujie Si and Karthik Narasimhan](https://arxiv.org/abs/2506.07982). Credit the benchmark authors for the simulations. Credit Ahmadreza Samadi for the derived cross-trial comparison and calculator.

The [original coding method](https://github.com/ahmadreza-smdi/ai-decision-check/blob/approval-workload-v1.0.0/approvals/METHOD.md) and [input manifest](https://github.com/ahmadreza-smdi/ai-decision-check/blob/approval-workload-v1.0.0/approvals/sources.json) describe the four result files, source hashes and six order tools. Each row of [the input](https://github.com/ahmadreza-smdi/ai-decision-check/blob/approval-workload-v1.0.0/approvals/runs.csv) gives a configuration, trial, task, binary benchmark reward and ordered change requests. Task and trial numbers start at one here. T013 corresponds to task ID 12 in the archive. Identifiers for orders restart within every run. Do not join orders across runs.

All four configurations used GPT-4.1 as the user simulator. Their settings and sets of successful tasks differ. Compare a task to itself within one configuration. The same 114 scripted tasks recur, so the 456 series are dependent. Outcomes may differ even for the same task. A pass means the recorded reward was one. It cannot certify consent, procedure, safety or customer satisfaction.

The local plan fixed the primary group, counting rules, paired comparisons and GPT-4.1 example before computing matched counts. Earlier aggregate workload and error results were known. This was not an independent preregistration. T013 is the first ascending variable task ID for full GPT-4.1 with four passes. The equal totals for Claude 3.7 Sonnet are an exploratory illustration found after calculation.

## How to read the files

- [tiers.csv](tiers.csv) counts tasks at each pass tally from zero to four. Each configuration has 114 tasks. [groups.csv](groups.csv) includes every task, all four trial counts for each review rule, and the maximum minus the minimum. The suffix is the one-based trial index. Restrict to `passes=4` before comparing loads for repeat successes.
- [summary.csv](summary.csv) counts a task as variable when its range exceeds zero. The primary rule counts every attempted cancellation, return, exchange or change of address, items or payment on an order. It includes retries and calls receiving errors. A tool request need not have changed the order. The alternative rules count distinct pairs of local order and action type per run, or one check per conversation containing any request. An unchanged count can still conceal different actions.
- `all_pass` includes tasks with no requests. The alternative denominator `active` removes only those with zero in all four trials. Removing them leaves the numerator unchanged. For GPT-4.1 the primary count is 7 of 60, or 7 of 54 after that exclusion. A single zero in a series does not remove a task.
- [capacity.csv](capacity.csv) compares two different trial indices on the same eligible tasks. Treat the first count as a hypothetical allowance and the second as demand. For each task subtract allowance from demand. `short`, `exact` and `spare` count positive, zero and negative differences. `fixed_gap` sums positive differences. `pooled_gap` sums all differences first and sets a negative result to zero. This last calculation assumes every slot is transferable within a trial, regardless of permission, expertise or timing.
- The summary sums those columns over all 12 ordered pairs. For example, the 60 GPT-4.1 tasks yield 720 comparisons under the request rule. There are 22 short, 676 exact and 22 spare. The 22 short comparisons lack 25 checks in total, or 13 with full pooling within each trial comparison. Swapping the two trials forces equal numbers of short and spare cases. These totals reuse observations. They are neither independent events nor the number of extra people to hire.

## Reproduce locally

Extract the ZIP and use Python 3.10 or later in the extracted directory. In a repository checkout run the same commands in `approvals/repeats`. The program reads `runs.csv` in the current study directory when packaged, or in its parent in the repository. It validates the exact bytes before calculating. No network, credentials, external packages or new model calls are needed.

~~~sh
python3 -B repeat.py
python3 -B -m unittest -v
python3 -B repeat.py --out regenerated
~~~

The first command compares all four tables byte for byte. The last creates a new directory and will refuse to replace one. For a spreadsheet inspection, open groups.csv, filter on an agent and four passes, and count positive entries in requests_range. The archive and the [Sierra Research license](https://github.com/ahmadreza-smdi/ai-decision-check/blob/approval-workload-v1.0.0/approvals/Sierra-LICENSE.txt) are credited in the download. It includes the coded runs and license, without transcripts or original order IDs.

Open `Samadi-Repeat-Review.html` offline to select a configuration, unit and ordered pair. The lower panel compares all four counts for one task. Editing those values only changes that panel. External reference links go online when followed.

## Limits

The review rules are hypothetical. Reviewers might stop or change a trajectory. No actual authorizations, staff time, queues, real purchases, intervention effects or future probabilities are observed. Four successes select a particular subset. Include unsuccessful attempts and local handling times in operational planning. The result cannot rank configurations or estimate production staffing. Analysis and translations used AI assistance. No independent review is recorded.
