# Can you compare two review queues when only one has labels?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 30 December 2026 · [English](README.md) · [فارسی](README.fa.md) · [العربية](README.ar.md)

**Check the files that change hands.** A property team has time to review 45 estimates. Two rules each put 15 large errors in front of the reviewer. Only seven of those errors appear on both lists.

What if the first 29 choices cannot change? [Compare two ways to fill 16 more review slots in Python](../property/extra-reviews/README.md).

[Download the offline calculator](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/review-switch-v1.0.0/Samadi-Review-Switch.html) · [Full study ZIP](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/review-switch-v1.0.0/Samadi-Review-Switch-1.0.zip) · [All 48 comparisons](examples.csv)

## Would you switch from distance to price range?

In a [replay of 157 historical sales in Taiwan](https://github.com/ahmadreza-smdi/ai-decision-check/tree/valuation-review-v1.0.0/property/review), I kept the estimate fixed at the median unit price of the five nearest earlier sales. A large error means a difference of at least 20% of the recorded unit price. I used the 30% review limit in each of four periods, rounded down separately. A starts with the most distant fifth neighbour. B starts with the widest spread among the five prices.

| Where a case appears | Files | Large errors after checking all cases |
|---|---:|---:|
| Both lists | 20 | 7 |
| A only | 25 | 8 |
| B only | 25 | 8 |
| Neither | 87 | 14 |

**Hide the outcomes outside A.** You know A includes 15 large errors. You know B includes seven from the shared files, plus anywhere from zero to 25 from its own files. B could have **eight fewer or 17 more** than A, or anything in between. Counting an unchecked estimate as correct makes A look better by construction.

**Reveal the 25 files only B selects.** Eight have large errors. B ties A, but the swap drops eight large errors and adds eight others. Uncovering all 87 remaining outcomes would change neither list’s score. It tells you both lists missed 14 errors in common. Each list missed 22 in total.

## Try a second business problem

Choose **Support** and load the example. In the [BANKING77 comparison](https://github.com/ahmadreza-smdi/ai-workflow-cost/tree/review-queues-v1.0.0/examples/disagreement) a fixed word classifier assigns a category to 3,080 English requests. A selects disagreements with a classifier that also uses word pairs. B selects small gaps between the top two scores of the original classifier. Both select 351 requests.

With only A checked, B could include 128 to 300 mismatches against the supplied labels. A includes 226. Choose **Either list (union)** and load again. Checking B’s 172 additional cases reveals 103 mismatches and brings B to 231. The five extra mismatches conceal 98 that would leave the queue.

## Use your own counts

1. Freeze the same cases, decisions and definition of error before review. Match the lists by a stable case ID. Count a case once, including cases neither list selects.
2. Select **Enter my counts**. For each group, enter total cases, confirmed errors and unknowns. Unchecked cases belong in unknowns. Correct cases are the remainder. No case text or IDs are needed.
3. Read the range for B minus A. If it crosses zero, either rule could lead. When all the unknowns are shared or outside both lists, the difference is exact even if the absolute totals remain uncertain.

This is a selective labels problem. The examples deliberately hide known outcomes to show what someone with partial records could infer. They were chosen after seeing the underlying studies. Only the routing rule changes. A different prediction, a correction, or an intervention that changes the outcome requires another evaluation. A referral is no guarantee of a successful correction. Review time, consequences and savings were not measured.

[Method and tests](METHOD.md) · [Sources, changes and licence](SOURCES.md) · [Citation](citation.bib)

Analysis with AI assistance, without independent review. Derived data from [I-Cheng Yeh](https://doi.org/10.24432/C5J30W) and [Casanueva et al.](https://aclanthology.org/2020.nlp4convai-1.5/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
