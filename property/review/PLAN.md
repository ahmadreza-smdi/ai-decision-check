# Which automated property estimates should a person check first?

Ahmadreza Samadi · 30 December 2026

This is a follow-up to the [comparable sales study](https://github.com/ahmadreza-smdi/ai-decision-check/tree/comparable-sales-v1.0.0/property/comparables). Its estimates, individual errors and aggregate results were already available. These queue rules were written before computing this comparison. It is exploratory and has no independent holdout or external review.

## Main question

With capacity for at most one in five estimates in each date group, which review rule places more of the large errors on the desk? A large error here means that the absolute difference between the simple five-sale median and the observed price per unit area is at least 20% of the observed price. This is an illustrative cutoff. It is not a professional standard. Do not use any target price, observed error or later transaction to prioritize the queue.

Use all 157 tests in the four original date groups. Fix the queue size at the floor of 20% of each group size. No unused places move to the next date group. Assume the estimates in each group can be compared together before seeing their recorded prices. Evaluate four rules separately. In every case, rank larger values first.

- Spread. Highest minus lowest unit price among the five earlier nearest sales.
- Distance. Largest distance among those five earlier sales.
- Repeats. Five minus the number of distinct recorded coordinate pairs among those sales.
- Disagreement. Absolute gap between the five-sale median and the median from five distinct locations in the original comparison.

## Report

For each rule, use smaller original row ID first when tied, only as a reproducible example. Also report the minimum and maximum possible number of large errors selected across all boundary ties. Compare with the expected number from uniform selection without replacement within each group. Report large errors left outside the queue. Include counts by date group and direction of the miss, plus a case-level trace. Show all combinations of capacity and error cutoff from 10%, 20% and 30%, with the same four rules. No selecting a different main result after inspecting the tables.

Include the review effort implied by a user-supplied time per check. Do not equate selected cases with corrections, losses avoided or savings. A large deviation can reflect information absent from the model. Repeated coordinates need not be duplicate transactions. No claim about present-day property values, real-world costs or the best general review rule follows from this historical example.
