# Comparing error counts with partial labels

Ahmadreza Samadi · [Worked examples](README.md) · [Attribution](SOURCES.md)

## What is identifiable?

Take a fixed set of case IDs and a single binary error indicator per case, defined before review. Assume the error status of each case is invariant to the queue choice. A and B select subsets for human review. Classify each case as shared, only A, only B or neither. Within group g count n cases, e known errors and u unknown outcomes. Require e + u ≤ n. All other cases in the group have been checked and are correct under the chosen definition.

The target is the **difference in the number of errors selected**, B minus A. Shared cases contribute the same amount to each total and cancel. Cases outside both contribute zero. Write a and b for the groups unique to A and B, respectively. If the outcomes can vary freely subject to the supplied counts, the endpoints are

~~~text
minimum = e_b − e_a − u_a
maximum = e_b + u_b − e_a
~~~

For the minimum, every unknown in A only is an error and every unknown in B only is correct. Reverse the assignments for the maximum. All intervening integers are attainable by changing one outcome at a time. Width equals u_a + u_b. Subtracting separate total ranges can be too pessimistic when shared outcomes are unknown. Example: two identical lists always tie, even if neither has any labels.

The absolute number of errors outside B uses the A-only and neither groups. Add their known errors to obtain the minimum. Add their unknowns too for the maximum. These ranges are conditional possibilities, without probabilities or sampling assumptions. An independently known total or dependencies between errors can narrow them. Unknowns that affect the difference bound the additional labels needed to know the exact count difference. A decision about its sign may take fewer.

## Reproduce

From the [study ZIP](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/review-switch-v1.0.0/Samadi-Review-Switch-1.0.zip), using Python 3.10 or later and no external packages, run

~~~sh
python3 switch.py
python3 -m unittest -v
python3 switch.py --out new-results.csv
~~~

The first command verifies the three input hashes and checks all output bytes. The third writes a new file only. The standalone reader has two preloaded examples in three views and takes manual counts. The CSV includes all 16 comparisons in all three views. The test suite also enumerates every possible missing-error count in 9,999 small tables.

For a custom calculation use the four disjoint groups in this order, with tuples of (cases, confirmed errors, unknown outcomes).

~~~python
from switch import compare

result = compare([(20, 7, 0), (25, 8, 0), (25, 0, 25), (87, 0, 87)])
print(result["delta_low"], result["delta_high"])  # -8 17
~~~

Each input must be an integer from 0 to 9,999,999. Include at least one case. Unequal review volumes are allowed. Compare the workloads before interpreting a larger count. The calculator cannot check ID alignment, case omissions or the validity of the labels.

## Columns and examples

- In [examples.csv](examples.csv), each group has cases, errors and unknown counts. The current and proposed column prefixes denote exclusive groups. Slots include shared cases. The fields min_a through max_b give the number of errors selected. Delta is B minus A. Unresolved difference counts unknowns in just one list. Unresolved total counts all unknowns. The final pair bounds errors missed by B.
- The current view hides all outcomes outside A. Union reveals B-only outcomes too. Complete uses every label. Outcomes are masked deliberately. No ranking changes across these views.
- For property rows the two numbers in the ID are the percentage capacity per period and the percentage error cutoff. [Trace](trace.csv) has within-period ranks and recorded and estimated unit prices in hundredths of the source unit. Use the first ranks through the [period budget](periods.csv) for each rule. Compute absolute deviation divided by recorded price, including equality at the cutoff. Recompute from prices, since the trace’s selected and large flags apply only to the 20/20 example. Original ties use increasing ID. See [the valuation method](https://github.com/ahmadreza-smdi/ai-decision-check/blob/valuation-review-v1.0.0/property/review/METHOD.md).
- For support rows take [the original comparisons](comparisons.csv). The ID gives sample, primary model and partner. The primary prediction stays fixed. A selects disagreements. B selects the same number with the smallest primary score gaps. Words uses individual words, pairs adds adjacent pairs, chars uses character trigrams. Six ordered model choices use all test requests. The distinct sensitivity check keeps the first occurrence of each token sequence. Reuse shared IDs, queue sizes and mismatch counts for the four groups. See [the support method](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/review-queues-v1.0.0/examples/disagreement/METHOD.md).
- In the property example the B-only outcomes settle the tie. For support, changing from A to B adds 103 mismatches and removes 98. Their relative harm is unknown. A team may need to inspect losses individually and sample cases outside both lists.

These examples are exploratory, chosen with the results already visible. The 48 rows reuse data. They are not independent trials. No customer data, measured review costs or causal effect of human intervention are claimed. No automatic decision or recommendation follows from the count. The [selective labels literature](https://doi.org/10.1145/3097983.3098066) describes the wider evaluation problem. This arithmetic does not estimate counterfactual outcomes.
