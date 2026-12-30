# A second round of property review

Ahmadreza Samadi · 30 December 2026 · Exploratory follow-up

A team has already chosen the first 29 files for manual review and can now check 16 more. Should it keep using its original ranking or take the first still-unchecked files from a different one? Compare this with starting both lists from scratch. Use the same review budget in each period.

The analytical example uses I-Cheng Yeh's Real Estate Valuation data and the earlier [frozen ranks](https://github.com/ahmadreza-smdi/ai-decision-check/tree/valuation-review-v1.0.0/property/review) and [two separate expansions](https://a-samadi.com/writing/property-data-enrichment.html#more-reviews). Estimates, ranks, outcomes, aggregate comparisons and membership of the two separate expansions have already been examined. The existing demonstration starts with different lists. Its six extra errors versus two are not the answer to this question. This note precedes the calculation using a common first list. No independent holdout.

1. Begin with the distance ranking, prioritizing the farthest fifth nearest previous sale. Take the first floor(0.20 × n) sales per period. Lock these IDs. Never use prices or outcomes of the target sales to select files.
2. Within each period, add floor(0.30 × n) minus floor(0.20 × n) files. Either continue by distance or use descending price range of the five neighbours, skipping every file already selected. Break ties by lower source ID. Count large errors among additions using absolute gap at least 20% of recorded unit price. Compare counts and overlap of IDs, including shared errors, under both options. Show all four periods even if the outcome reverses.
3. Reverse the first ranking as a sensitivity check. Repeat at 10% and 30% error thresholds without selecting a new list. Reverse the tie order at both stages. Report sensitivity to ties.
4. Calculate the exact distribution of additional errors from uniformly drawing the same number without replacement in each remaining period. Show its expected count as a descriptive comparison. This conditional reference needs complete labels. It does not give a confidence interval for the next market.
5. Provide an executable, offline notebook with a worked example, stable case IDs, exact source credit and a method readers can apply with their own rankings. Keep private records off public services.

The comparison assumes equal review cost per file, fixed estimates and fully observed outcomes. It counts which estimates reach the list. Actual correction, time, price forecasts and business gains were not measured. Analysis with AI assistance, without independent review.
