# Human review with an existing list

Ahmadreza Samadi · 30 December 2026 · [Question](README.md) · [Plan](PLAN.md) · [Notebook](extra-reviews.ipynb)

## First freeze the IDs

A team chooses 29 files by distance. Its final budget is 45. Replacing the list would discard earlier work. I kept all 29 and filled only the new places. For each of four periods, take the floor of 20% and of 30% of its case count. The difference is the extra capacity in that period. Cases cannot move between periods. Review time per case is assumed equal.

The input scores use only earlier sales. Distance is the distance to the fifth nearest earlier sale. Spread is the highest minus lowest price per unit area among the same five. Higher values have priority. Ties go to the lower source ID in both stages. The switch rule drops already selected files and takes the top remaining files by the other score. A large error has absolute gap at least 20% of the observed unit price. Compare only after selecting. The [notebook](extra-reviews.ipynb) removes target prices and estimates from the input to selection.

| Period in source order | Cases | Locked by distance | New places | Large errors already on list | Added by distance | Added by spread |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 29 | 5 | 3 | 3 | 1 | 2 |
| 2 | 58 | 11 | 6 | 2 | 0 | 1 |
| 3 | 47 | 9 | 5 | 6 | 0 | 1 |
| 4 | 23 | 4 | 2 | 2 | 1 | 1 |
| Total | 157 | 29 | 16 | 13 | 2 | 5 |

The first 29 contain 13 large errors. For the new places, distance adds large errors on sales 216 and 313. Spread adds large errors on 48, 221, 324, 372 and 380. The added lists share three files (43, 101, 15) and no large errors. Continuing leaves 22 large errors outside review. Switching leaves 19. Both approaches miss more than half of all 37 large errors.

## What changes the comparison?

- **Initial choices.** Choosing the first 29 by spread puts 9 large errors on the initial list. Continuing by spread adds 6 and changing to distance adds 8. The two sets of new places then share seven files and four errors. Computing 15 minus 13 from two independently chosen lists would miss this change in membership.
- **Error definition.** Starting by distance, the difference between switching and continuing among the new places is +1, +3 and +3 at thresholds 10%, 20% and 30%. With a 10% threshold, switching loses one error in the second period. Starting by spread, the aggregate differences are +2, +2 and +1.
- **Ties.** Giving priority to higher IDs throughout changes some selections but leaves these aggregate differences unchanged. This check compares two conventions. It does not enumerate every possible tie order.
- **Random selection.** Keep the first 29 by distance and draw the remaining 16 uniformly without replacement inside each period. The expected number of additional errors is 2.883, rounded. In a period with N remaining cases, E errors and K places, there are C(E, j) × C(N − E, K − j) ways to get j errors among C(N, K) draws. The calculation combines the independent period counts by convolution. It uses complete historical outcomes. The probabilities describe the stated draw procedure only.
- **Missing outcomes.** A list of human corrections alone cannot establish how many errors the other list would contain. Record the locked files and both alternatives before assessment. Review files unique to each option using one definition of error. If some results are unknown, use [bounds for partial labels](https://github.com/ahmadreza-smdi/ai-decision-check/tree/review-switch-v1.0.0/review-switch).

## Reproduce

From the extracted folder with Python 3.10+ and its standard library, run

~~~sh
python3 extra.py
python3 -m unittest -v
~~~

- [review-capacity.csv](review-capacity.csv) contains all 157 rows. Input fields used are id, period, distance_mm, price_range_x100, estimate_x100 and unit_price_x100. Divide price fields by 100 for source units of 10,000 New Taiwan dollars per ping. The inherited group columns describe separate expansions. The new selector ignores them and the earlier error flag.
- [files.csv](files.csv) lists 29 locked files and two alternative sets of 16 for each starting rule and tie convention. Positions restart in each group and period. Never add both alternatives to a plan.
- [results.csv](results.csv) includes one row per period and one total for every configuration. Change means the number of large errors under the switch rule minus those under continuation for the new places.
- [random.csv](random.csv) gives counts of extra errors and exact probabilities as numerator and denominator. Read integers with arbitrary precision. The distribution is conditional on the locked IDs and known labels.

The underlying data and outcomes had already been studied. These are exploratory comparisons of fixed lists in a single historical sample. No new model was fitted. Review quality, time spent, monetary returns and generalization to other markets remain unmeasured.

[Sources and licence](SOURCES.md) · [BibTeX](citation.bib) · [RIS](citation.ris)
