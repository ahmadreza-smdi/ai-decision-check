# Stress testing an AI review limit with four repeated trials

Ahmadreza Samadi · 30 December 2026 · Version 1.0.0

## What question does this answer?

You can check C requests in a trial. Keep each task’s four recorded counts. How few tasks have to exchange two of their own counts to make any trial need **more than C** checks? Every task can exchange one pair at most once. You can leave any task unchanged. A limit equal to the peak fits. No counts move between tasks. There is no assumed probability distribution.

## Counts and scope

The [June 2025 τ²-bench retail archive](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final) by [Barres and colleagues](https://arxiv.org/abs/2506.07982v1) supplies the simulations. The [four input hashes](https://github.com/ahmadreza-smdi/ai-decision-check/blob/e8d9a2f886508c301274279119679c11ba4e7ac6/approvals/sources.json), [counting method](https://github.com/ahmadreza-smdi/ai-decision-check/blob/e8d9a2f886508c301274279119679c11ba4e7ac6/approvals/METHOD.md) and [anonymized request file](https://github.com/ahmadreza-smdi/ai-decision-check/blob/e8d9a2f886508c301274279119679c11ba4e7ac6/approvals/runs.csv) support reconstruction.

[groups.csv](groups.csv) is unchanged from the [prior four-trial analysis](https://github.com/ahmadreza-smdi/ai-decision-check/blob/936f1843cecc2bed57eb940ef0ff346cdce7acc3/approvals/repeats/groups.csv). Each of four agent configurations faced 114 scripted tasks four times with GPT-4.1 as the user simulator. The calculation uses agent, case, passes and requests_1 through requests_4. One call to cancel, return, exchange or modify an order’s address, items or payment counts as one request, including retries. Across 1,824 runs there were 2,757 such requests. A check per request is hypothetical.

The primary panel includes every task in each configuration. The second filters to tasks with a reward of one on all four trials. These sets differ across configurations. Do not rank agents by these counts. T096 refers to archive task 95. Both task and trial numbers here start at one. Swapping the counts for a task does not move a call, reward or customer interaction. It constructs a demand scenario using only totals.

## Why the answer is exact for this rule

1. Pick a target trial. Begin with the sum of its counts.
2. For each task subtract its count in this trial from its largest recorded count. That difference is its greatest possible gain for this target. It is attainable by a single swap with the trial holding that largest count.
3. For an allowance of k tasks, add the k largest positive gains, or all gains if fewer exist. No set of k swaps can raise this trial by more. Every chosen swap is possible together because each acts on a different row.
4. Repeat for all four targets. The greatest of the four bounds is achievable and covers every possible peak. The first allowance whose bound exceeds C is the minimum number of changed tasks. If none does, even aligning all task peaks cannot exceed C.

Ties go to the earliest target trial, then lowest task ID among equal gains and earliest donor trial among equal maxima. Each row of the curve is solved separately. An optimal example at the next allowance may use different swaps. The tool shows a maximum at the first violating allowance, not the smallest possible excess.

## Read the results

- [peaks.csv](peaks.csv) contains 208 rows. Each agent and subset has one row for every allowance from zero through the number of tasks with differing counts. The first row gives the recorded trial totals. The remaining rows show one maximizing arrangement. `used` can be below `allowed` on a plateau. In `swaps`, T096:4>2 means exchange the fourth and second counts for T096. The second trial receives the higher count. A vertical bar separates swaps.
- [limits.csv](limits.csv) contains 116 rows. Capacities run from each recorded peak through the sum of task maxima. If `possible` is zero, the minimum and scenario peak are blank. A smaller capacity than the recorded peak takes zero changes to exceed. Larger limits cannot be exceeded within this test.
- The [offline exercise](Samadi-Review-Stress.html) uses the same eight panels and accepts four ordered counts per row. Enter counts only. No account or network is needed for the calculations.

## Reproduce the results

Extract the ZIP and use Python 3.9 or later from the extracted directory. The scripts use only the standard library.

```sh
python3 stress.py
python3 -m unittest -v
python3 stress.py --csv example.csv --capacity 4
```

The example uses two tasks. Their recorded peaks coincide only after rearranging one row. To try another workload, copy the example header and supply 1 to 500 rows of four nonnegative integers each, at most 1,000,000 per entry. Use the same trial order throughout. The tests use a second method that tracks the minimum cost of every attainable total in each column. They also enumerate all swaps on every two-row binary input, replay each saved example and check the CSV files byte for byte.

## Limits and credit

The earlier 97-check workload was known when this follow-up was designed. The examples were selected after inspection. AI helped prepare the code, analysis and translations. There was no independent review. Counts alone give no evidence of consent, service quality, queue delays, review minutes or staffing. Shared shocks and other dependencies can make rearrangements unrealistic. A new task or a count outside the four observations can also exceed these bounds. Test plausible co-occurrences separately.

Cite [Samadi’s calculation](citation.bib) with the [benchmark paper](https://arxiv.org/abs/2506.07982v1). See [Sierra Research’s license](Sierra-LICENSE.txt) for the source material.
