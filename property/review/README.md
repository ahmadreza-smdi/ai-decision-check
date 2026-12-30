# Which automated property valuations should a person check first?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 30 December 2026 · [English](README.md) · [فارسی](README.fa.md) · [العربية](README.ar.md)

**Given 29 reviews, ranking by distance to the fifth nearest sale put 13 of 37 large errors in front of a person. The other 24 would have passed through unchecked.** If the aim is to catch most large errors, the distance rule on its own falls short here.

What if the first 29 choices cannot change? [Compare two ways to fill 16 more review slots in Python](../extra-reviews/README.md).

[Download the offline reader](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/valuation-review-v1.0.0/Samadi-Valuation-Review.html) · [All files](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/valuation-review-v1.0.0/Samadi-Valuation-Review-1.0.zip) · [Full results](results.csv) · [Case list](trace.csv)

## What would the team actually see?

Take 157 historical sales in Taiwan. Estimate each unit price using the median of the five nearest earlier sales. A large error here is a gap of at least 20% of the recorded unit price. The list is ordered before the recorded price is used to score it. Each rule gets the same capacity, at most a fifth of each date group. Rounding down separately gives 5 + 11 + 9 + 4 places.

| Put these files first | Large errors on list | Left out | On list if ties change |
|---|---:|---:|---:|
| Farthest fifth neighbour | 13 | 24 | 13 |
| Widest price range among the five | 9 | 28 | 9 |
| Largest gap between estimates using five sales and five distinct locations | 7 | 30 | 7 |
| Most repeated coordinates among the five | 1 | 36 | 1–3 |

Random selection within each group would put about 6.69 large errors on the list on average. Of the 13 selected by distance, 5 were overestimates and 8 were underestimates. Allowing an illustrative 15 minutes per file would mean 7 hours 15 minutes of work. No reviewer was timed.

## Two lists of 29 share only eight files

- **Sale 171.** Estimate 17.40, recorded 14.40. The fifth sale was about 873 m away. Distance put it second in its group. Price range left it out.
- **Sale 221.** Estimate 47.10, recorded 78.30. The fifth sale was only about 200 m away, but the five prices spanned 28.10 units. Price range put it first. Distance left it out.

Prices are in 10,000 New Taiwan dollars per ping, about 3.3 m². Open the reader locally and switch between included and excluded files. Raise capacity to 30% for 45 places. At the original cutoff both rules now include 15 large errors. Raise the error cutoff to 30% too and the price range includes 10 of 17, distance 9. **Test a rule against the misses your team cares about, including a sample outside the queue.**

This exploratory follow-up reuses known errors. It measures which cases get selected, without assuming that anyone corrects them. The estimates are a simple baseline. This is no test of a commercial product or current market, and gives no appraisal or savings estimate. Analysis with AI assistance, without independent review.

[Method and reproduction](METHOD.md) · [Plan](PLAN.md) · [Date groups](periods.csv) · [Previous study](https://github.com/ahmadreza-smdi/ai-decision-check/tree/comparable-sales-v1.0.0/property/comparables) · [Cite this analysis](citation.bib)

Adapted from I-Cheng Yeh (2018), [Real Estate Valuation](https://doi.org/10.24432/C5J30W), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Sources and changes](SOURCES.md).
