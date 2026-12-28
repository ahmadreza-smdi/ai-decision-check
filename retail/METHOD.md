# Reproduce the repeat purchase test

Ahmadreza Samadi · 29 December 2026 · [Version 1.0.0](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/repeat-purchase-v1.0.0)

A buyer evaluating a prediction tool can ask two different questions. Does adding gross spending to an existing model help? Does the richer model beat a simple rule the team could use without fitting anything? At 100 places per period the answers differ in size.

| Places per list | Places | Most recent | Most days, then latest | RF | RFM |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 200 | 94.47 | 185.67 | 185 | 184 |
| 100 | 400 | 174.82 | 343.5 | 339 | 345 |
| 200 | 800 | 321.22 | 603.1 | 619.4 | 636 |

The primary comparison is RFM against RF at 100 places. Across four periods the observed difference was 6 hits in 400 places, or 1.5 percentage points. Against the rule that sorts by purchase days and breaks ties by recency, the expected difference was 1.5 hits in 400 places, or 0.375 percentage points. At 50 places the ordering changes. These are descriptive differences from one test, with no claim of statistical significance.

## Run locally

Download **Online Retail.xlsx** from [UCI](https://archive.ics.uci.edu/dataset/352/online%2Bretail) and unzip it without re-saving the workbook. Use the original file only. This package contains aggregate results, code and tests. The offline [reader](index.html) needs no workbook or installation. Its links to external sources require a connection.

To reproduce the figures, use a fresh Python 3.13 environment in this directory. The cross-check requirements include the base dependencies. Only installation and the separate source download need the network.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r crosscheck-requirements.txt
python3 -B -m unittest -v
python3 -B retail.py "/path/to/Online Retail.xlsx" --check
python3 -B crosscheck.py "/path/to/Online Retail.xlsx"
```

With only [requirements.txt](requirements.txt) installed, you can run the tests and the main analysis. Omit `--check` to print the four primary outputs to the terminal. The scripts use local files only. Both verify the original workbook SHA-256 before processing.

```text
43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d
```

## From invoice lines to cases

Daqing Chen (2015). [Online Retail](https://archive.ics.uci.edu/dataset/352/online%2Bretail). UCI Machine Learning Repository. [DOI](https://doi.org/10.24432/C5BW33) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The source describes one UK online retailer with many wholesale customers. These are new aggregations of that historical dataset. From 541,909 lines, exclude the first applicable reason in order. Remove 135,080 missing customer IDs, then 8,905 cancelled or missing invoice numbers, then zero further nonpositive or missing quantities, then 40 nonpositive or missing prices. The remaining 397,884 lines refer to the full file before windowing. See [filter counts](filters.json). Keep repeated lines and positive charges as recorded. A purchase can later be reversed. Gross value here is no estimate of net sales.

For each cutoff, include one case per ID with a qualifying line during the 84 days immediately before the cutoff. Count a hit if that ID has a qualifying line during the 28 days starting on the cutoff. Use recorded dates and exclude the upper endpoint of each interval. For example, on 11 August the history covers 19 May through 10 August 2011 and outcomes cover 11 August through 7 September.

The first six of [ten periods](periods.csv) train the models. The four test windows start on 11 August, 8 September, 6 October and 3 November 2011. Outcomes stop before 1 December. Of 8,263 eligible ID-periods in the test, 2,972 include a later purchase. There are 3,120 distinct eligible IDs. Repeated IDs and overlapping histories make the rows dependent. The models stay frozen even as later histories include newly observed purchases. This is a time split for active customers, with no test of transfer to unseen retailers.

## Four rankings

1. **Recent** sorts by the fewest days since the most recent purchase (R).
2. **Frequent** sorts by the most distinct purchase days (F), then the fewest days since purchase. This rule uses two fields and no learned parameters.
3. **RF** uses R and F in logistic regression. RF here means recency and frequency.
4. **RFM** adds gross spending (M) in pounds, the sum of quantity times unit price.

Transform each input with log(1 + x), then centre and scale using pooled training means and population standard deviations. Minimize summed binary log loss plus half the sum of squared slopes, leaving the intercept unpenalized. Round the linear score to 10 decimals and rank highest first. Customer IDs are grouping keys only.

## Reading the tables

[Each test period](results.csv) reports expected hits, the difference between the two models and the amount of selection weight that changes. [Totals](summary.csv) add the four periods at each fixed list size. The tables show six decimals after calculations with unrounded weights. The reader shows up to two decimals.

A tie covering the last place gets the number of remaining slots divided by the tie size as each case’s weight. Multiply weights by observed outcomes and sum. In October at 100 places the frequency rule gives 81 + 1 × 3/6 = 81.5. Its other periods give 86, 86 and 90. Across all four lists it could score 343 or 344. RFM scores 345 with either tie choice. These bounds describe possible tie resolutions, never a confidence interval.

The `shifted_weight` column is half the sum of absolute differences between RF and RFM selection weights. At 100 places, 46.25 places of weight moved across four periods. This does not count distinct people and does not specify which concrete tied lists would overlap.

The [analysis plan](PLAN.md) was written locally before the workbook was retrieved. It was never registered externally. The main analysis follows that plan. The [tie bounds](ties.csv) and distinct ID count are supplementary checks added after viewing the results. For each boundary group the extra check reports hits strictly above it, group size, places left and later buyers inside the group. The worst and best totals fill the group with nonbuyers or buyers first, respectively.

The [primary program](retail.py) uses openpyxl, NumPy, Newton updates and rational weights. A [second implementation](crosscheck.py) reads worksheet XML, groups with pandas, fits with SciPy BFGS and uses minimum and maximum ranks to verify all tables, including the tie bounds. A second implementation checks arithmetic and implementation choices. Both share the same study design.

## Decision limit

No campaign took place. Predicting who bought again cannot tell us who bought because of a message or what a business would earn. To assess a purchase decision, first compare against the existing rule on a later period from your own operation at the actual review capacity. To estimate campaign impact, use a separate design with a credible untreated comparison.

AI assisted with analysis, code, writing and translation. No independent review. Cite [this analysis](CITATION.cff) and the original UCI dataset separately. The source credit and CC BY 4.0 link above describe the source data. The original workbook, IDs, individual scores and predictions are excluded.
