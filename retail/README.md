# Does customer spending improve repeat purchase prediction?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

**Across four lists of 100, a model using spending history picked 345 cases with another purchase in the next 28 days. Sorting by purchase days, then by most recent purchase, picked 343 or 344. The answer depends on one tie.**

[Offline reader](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/repeat-purchase-v1.0.0/Samadi-Repeat-Purchase.html) · [Complete study](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/repeat-purchase-v1.0.0/Samadi-Repeat-Purchase-1.0.zip) · [BibTeX](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/repeat-purchase-v1.0.0/Samadi-Repeat-Purchase.bib) · [RIS](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/repeat-purchase-v1.0.0/Samadi-Repeat-Purchase.ris)

## Expected hits across four lists

| Places per list | Places | Most recent | Most days, then latest | RF | RFM |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 200 | 94.47 | 185.67 | 185 | 184 |
| 100 | 400 | 174.82 | 343.5 | 339 | 345 |
| 200 | 800 | 321.22 | 603.1 | 619.4 | 636 |

Fractional counts average over equally ranked choices at the cutoff. Values are rounded to two decimals.

Each period uses 84 days of history. R counts days since the last purchase. F counts distinct purchase days. M adds up gross spending in pounds. The RF and RFM models use logistic regression fitted on the first six periods, then held fixed for the final four.

At 100 places per period, adding spend to RF found six more successful cases. The gains were 3, 2, −2 and 3. With only 50 places the model with spend fell behind. Both comparisons use the same test periods.

## Why half a hit?

In October the simple rule had 81 hits above the cutoff and one place left. Six IDs tied, and three bought again. A random choice adds half a hit on average. This explains 343.5 across all four lists.

## Before buying a model

Ask the supplier to beat the rule you can run today at the number of cases you can actually review. Then ask what it costs to collect and maintain each extra input.

One historical UK retailer with many wholesale customers. The same ID can qualify in several periods. A hit is an ID with a later qualifying purchase in that period. Nobody was contacted. The results cannot tell you whether a campaign would change sales.

[Reproduce the analysis](METHOD.md) · [Totals](summary.csv) · [Results](results.csv) · [Cutoff ties](ties.csv) · [Periods](periods.csv)

Daqing Chen (2015). [Online Retail](https://archive.ics.uci.edu/dataset/352/online%2Bretail). UCI Machine Learning Repository. [DOI](https://doi.org/10.24432/C5BW33) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Filtered and grouped by customer and date for this analysis. Only aggregates are shared. Prepared with AI assistance. No independent review.
