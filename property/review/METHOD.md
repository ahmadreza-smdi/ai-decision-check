# How the review queues were built

Ahmadreza Samadi · Version 1.0.0 · [Question and results](README.md) · [Design note](PLAN.md) · [Attribution](SOURCES.md)

## Reproduce the numbers

Extract the [study ZIP](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/valuation-review-v1.0.0/Samadi-Valuation-Review-1.0.zip) or open this directory in a checkout. With Python 3.10 or later, from this directory run

```sh
python3 queues.py
python3 -m unittest -v
```

The first command verifies both input digests, then compares all three rebuilt tables byte for byte. To save a fresh copy, run `python3 queues.py --out replay` with a directory name that does not exist. No packages or network access are required. The HTML file is a standalone reader with embedded results. Changing the CSVs does not change it.

## Inputs and selection

[Cases](cases.csv) and [earlier sales](evidence.csv) are unchanged outputs of the [five-sale comparison](https://github.com/ahmadreza-smdi/ai-decision-check/tree/comparable-sales-v1.0.0/property/comparables). To start from the original 414 sales instead, follow that version’s reproduction instructions and compare its two output files with these inputs. The source is I-Cheng Yeh’s [Real Estate Valuation](https://doi.org/10.24432/C5J30W), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Test sales come from the last four of twelve recorded date codes, in groups of 29, 58, 47 and 23. Earlier test groups can supply evidence for later ones. Recorded dates and coordinates are coarse.

Use the median unit price of the five geographically nearest earlier transactions as the estimate. The four signals use earlier data only. Sort within each group by decreasing signal and then increasing source row ID. Assume the team has all estimates for a group before prioritizing, without knowing their sale prices.

- `distance` is the maximum distance to those five sales, in millimetres as calculated from recorded coordinates. This precision is computational.
- `spread` is the highest of their five unit prices minus the lowest.
- `repeats` is five minus the number of different coordinate pairs among them. Shared coordinates do not establish duplicate transactions.
- `disagreement` is the absolute gap between the estimate and a second median using one earlier sale per location at the five closest distinct coordinate pairs. See the [earlier method](https://github.com/ahmadreza-smdi/ai-decision-check/blob/comparable-sales-v1.0.0/property/comparables/METHOD.md) for tie handling in the input data.

For group size N and capacity C percent, take the first floor(N × C / 100) files. Drop remaining fractions. Do not pool places across dates. At 20% this gives 29 reviews, even though a single queue for all 157 files would have 31. This assumption matters in small batches.

## Score only after sorting

Count a large error when 100 × |estimate − actual| ≥ cutoff × actual, where actual is the recorded positive unit price. Test capacity and cutoff independently at 10%, 20% and 30%. An error exactly at the cutoff counts. No observed price or error of a target is needed to rank it.

- [Results](results.csv) has 36 rows. [Periods](periods.csv) breaks them down into 144 rows. `large` counts all qualifying errors. `above_sale` and `below_sale` include only selected large errors and sum to `flagged`. The unselected count is `missed`.
- At a tied boundary with k open places, e large errors and b smaller errors among the tied files, the additional large errors range from max(0, k − b) to min(k, e). Add those bounds to the fixed count above the tie, then sum by date for `low` and `high`. These are tie bounds, not confidence intervals.
- `random` is the sum of reviews × large / cases across the individual date groups, the exact expectation for uniform selection without replacement. Import this fraction as text in spreadsheets. The primary expectation is 419471/62698, about 6.69. No random draw or significance test was used.
- [Trace](trace.csv) has one row per rule and sale for the 20% capacity and 20% cutoff. Within each rule, keep `selected=1` for the review list. Intersect the distance and spread lists by ID to obtain eight shared files. Set `large=1` and `selected=0` to see missed cases.

**Units.** The inputs and reader show unit prices in multiples of 10,000 New Taiwan dollars per ping (about 3.3 m²). In the trace, divide `estimate`, `actual`, `spread` and `disagreement` by 100. For instance, 1740 means 17.40. Divide `distance` by 1000 for metres. Periods are source codes. The reader multiplies the number of files by assumed whole minutes per file, from 1 to 480.

## Interpretation

This is an exploratory follow-up. Individual errors were known before the rules were specified. The design note preceded the comparison but was never independently registered. Geographic proximity ignores condition, building features and market changes. A gap does not establish that the transaction was wrong. One historical example cannot establish a policy. Test on a fresh period with the actual review capacity and record reviewer decisions and elapsed time, including audits outside the list. Analysis with AI assistance, no independent review.
