# Human review capacity for AI agents with separate queues

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 30 December 2026 · [English](README.md) · [فارسی](README.fa.md) · [العربية](README.ar.md)

## Data and scope

This exploratory follow-up uses Barres et al., [τ²-bench](https://arxiv.org/abs/2506.07982v1), and the [pinned June 2025 retail archive](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final). See the [original license](Sierra-LICENSE.txt). Samadi's [prior extraction method](https://github.com/ahmadreza-smdi/ai-decision-check/blob/6aabcb8957b45fd9ef2e590bc0a4d12b0a359b92/approvals/METHOD.md) and [coded runs](https://github.com/ahmadreza-smdi/ai-decision-check/blob/6aabcb8957b45fd9ef2e590bc0a4d12b0a359b92/approvals/runs.csv) give the event rules. The four source digests and locations are in [sources.json](https://github.com/ahmadreza-smdi/ai-decision-check/blob/6aabcb8957b45fd9ef2e590bc0a4d12b0a359b92/approvals/sources.json).

Count every attempted change including failed calls and retries. In each coded run, split requests on the vertical bar and use the action after the dot. Group by agent configuration and trial (one-based). Include runs with zero requests. The six counts in [batches.csv](batches.csv) correspond to cancellation, exchange, return, address change, pending item change and payment change. The last three refer to pending orders. The suffix after the underscore identifies the trial. All 114 tasks recur in each of 16 batches, with four configurations and four trials each. There are 1,824 simulated runs and 2,757 requests. Scores do not filter these data.

## Fixed teams

Assume one batch at a time. The same allocation must cover whichever one arrives. Each action goes to exactly one team. We assume all checks within a queue have equal cost, any two checks take the same effort across queues and teams can finish their allocation within the batch. No slots move across queues or batches. Payment changes always have a dedicated queue in this scenario. For each of the other five types, allow any grouping consistent with the maximum types per team. These are hypothetical constraints. Only apply groupings allowed by the actual workflow. Never use a calculation to relax an approval requirement.

For each team add its action counts within each batch. Reserve that team's largest sum. Add the team reservations to get slots per batch. A smaller reservation for any one team would miss at least one of its peaks. These peaks can occur in different batches. Compare all allowed partitions and retain every plan tied for the smallest total. Team names have no effect. Assigning the next type either to one existing group or to a new one enumerates each partition once. [All 52 plans](plans.csv) give the actual maximum team width, queue membership and peaks in matching order. A plus joins types within one queue. A vertical bar separates queues.

| At most this many types per team | Eligible plans | Minimum slots across 16 batches | Optimal plans |
|---|---|---|---|
| 1 | 1 | 206 | 1 |
| 2 | 26 | 197 | 1 |
| 3 | 46 | 193 | 1 |
| 4 | 51 | 192 | 1 |
| 5 | 52 | 190 | 1 |

At width two, cancellations and pending item changes need 76 slots, exchanges and returns 96, addresses 23, payments 2. The largest single batch has 190 requests. A separate optimization on each configuration's four batches needs 185 (Claude 3.7 Sonnet), 179 (GPT-4.1), 192 (GPT-4.1 mini) or 161 (o4-mini). Even the largest of the four separately optimized budgets is five below the single fixed plan. Data and configuration choices prevent any model ranking.

## Removing one batch

Before running this sensitivity check, the complete trial totals and partition minima were known. The example below was selected after examining all omissions. This is a retrospective illustration on a small set of repeated tasks.

1. Hold out each batch in turn. Use width two. Recompute the grouping and capacities using only the other fifteen.
2. Keep the chosen teams and slots fixed. In each queue count only demand above capacity in the omitted batch. Add those positive differences. Spare slots cannot offset a shortage elsewhere.
3. Save every tied plan in [omissions.csv](omissions.csv). Here all 16 fits have one optimum each. Five leave requests without a slot. The five shortages in row order are 5, 1, 1, 4 and 8. The total allocation covers the total count in every case.

For GPT-4.1 mini trial 3, 193 slots come from fitting fifteen batches at width **two**. The all-batch 193 above comes from width **three**. The plans differ. With that third trial restored, the 197-slot width-two solution pairs exchanges with returns. The test plan had paired exchanges with address changes. First decide which batches may inform the allocation.

## Reproduce or adapt

Extract the ZIP. Run from the extracted directory with Python 3.10+ and the standard library.

```sh
python3 teams.py --verify
python3 -m unittest -v test_teams
python3 teams.py example.csv --width 2
```

[Notebook](review-capacity.ipynb) contains the study counts and a separate worked example. Save a copy locally before experimenting. [The offline calculator](Samadi-Review-Teams.html) takes only six counts per line, in the order above. Each line is a separate batch. To reproduce a tied plan compare its **groups**, since the Python script sorts choices by name and the calculator uses generation order. Changing the counts clears the test selection. Choose the batch after editing.

For the command line, copy [example.csv](example.csv) and replace its three fictional rows. Preserve the header and add unique arbitrary batch codes of one to sixty ASCII characters starting with a letter, followed by letters, digits, underscores, dots or hyphens. Use one to 500 batches and six integer counts per row from 0 to 999999, without grouping marks or leading zeros. Use two or more batches for omissions. No identifiers, transcripts, order records or private data are needed.

Checks are hypothetical. Counts cannot establish service times, staffing, compliance, approval, actual waits or the chance of future overload. Intervention could alter later requests. Prepared with AI assistance, without independent review or endorsement. Credit the [analysis](citation.ris) and the benchmark separately.
