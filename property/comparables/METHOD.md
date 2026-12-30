# What changes when a location gets one vote?

Ahmadreza Samadi · 30 December 2026 · [Analysis plan](PLAN.md) · [Data and attribution](SOURCES.md)

## A check to run before accepting a list of comparable sales

Ask the supplier for the IDs and date groups of the transactions used in each estimate. Count distinct pairs of coordinates among the selected transactions. Then compare a rule that keeps repeated locations with a rule that limits each location to one price. Check errors separately at previously seen and new locations. A change in the count alone cannot show whether either set of sales is more appropriate.

## Reproduce the tables

Download the original ZIP from the [UCI data page](https://archive.ics.uci.edu/dataset/477/real+estate+valuation+data+set) and keep it compressed. In the extracted study directory run the following with Python 3.10 or later, replacing the path with your copy. No external packages or network calls are needed.

```sh
python3 -m unittest discover -v
python3 study.py "/path/to/uci.zip"
python3 study.py "/path/to/uci.zip" --out fresh-results
```

The first command tests the rules on artificial records. The second verifies input hashes and replays all three CSVs byte for byte. The third writes a new directory and refuses to replace an existing one. Keep the CSV line endings at LF. If a spreadsheet changes the date codes or Git changes line endings, use the unmodified study ZIP.

## Selection

Use the original record number, transaction date code, latitude, longitude and unit price. The 414 rows have 12 date codes. Use all 157 records in the last four codes as test sales. The initial pool contains 257 rows. For each new code, admit all earlier codes including past test periods. This is a rolling historical comparison. No same-period prices enter. The codes do not establish when trades became public.

For each test sale, rank earlier sales by spherical distance on a sphere with radius 6,371 km, rounded to millimetres for ordering. This precision is computational only. Prefer the larger date code, then the smaller source ID, to break ties. Coordinates are used as supplied. No radius cutoff or clustering. All three estimators take the median of five inputs.

* **Sales** uses the first five transactions. A pair of coordinates can contribute several times.
* **Locations** keeps the first transaction encountered at each of the five nearest distinct coordinate pairs. For each pair, this is a sale in its most recent earlier period.
* **Medians** uses the same five pairs. For each it takes the median of all prior prices at the pair, averaging the two middle prices for even counts.

For ID 12, the nearest five earlier IDs were 214, 287, 253, 343 and 411. They all had the same coordinates. Selecting one per pair kept 214 and brought in 210, 150, 362 and 24. The estimate fell from 53.50 to 47.90 against 58.10 observed. For ID 340 the corresponding estimates were 51.70 and 51.40 against 50.40. These examples were selected after analysis. The tables include every test row.

## Error and sensitivity

Absolute error is the absolute difference from the recorded unit price. MAE averages that error over tests. Units are 10,000 New Taiwan dollars per ping. A positive difference below means higher error than the sales rule. Differences use unrounded results. All rows except the two subgroups use the same 157 tests.

| Selection | Sales MAE | Locations MAE | Difference | Medians MAE |
|---|---:|---:|---:|---:|
| Five | 6.0083 | 6.8102 | +0.8019 | 6.6137 |
| Five, 77 with prior sale at the test pair | 4.8662 | 6.6506 | +1.7844 | 6.1987 |
| Five, 80 without one | 7.1075 | 6.9638 | −0.1438 | 7.0131 |
| Three | 5.8478 | 7.0146 | +1.1669 | 6.8261 |
| Seven | 6.0459 | 6.8064 | +0.7605 | 6.6987 |
| Five, prefer larger IDs on remaining ties | 6.0299 | 6.8586 | +0.8287 | 6.6137 |
| Five, omit prior sales at the test pair | 7.1471 | 7.2032 | +0.0561 | 7.0920 |
| Five, average within each of 117 test pairs first | 6.4392 | 6.7759 | +0.3366 | 6.7855 |

At previously unseen locations the one-sale rule reduced the **mean** slightly despite increasing error more often than decreasing it (17 increases, 14 decreases, 49 ties). The magnitude of a change matters. Seen status is evaluated at each test date, so a coordinate can enter both subgroups over time.

When all earlier sales at the test pair were excluded, the gap between the first two rules narrowed substantially. In this variant, using a median for each pair gave slightly lower error than the individual-sales rule. These descriptions do not establish which rule will work in another sample.

## Reading the files

* [cases.csv](cases.csv) contains one row per primary test, period code, eligible counts, whether the test pair had appeared before, location count among the first five sales, recorded price, predictions, absolute errors and space-separated sale IDs in rank order.
* [evidence.csv](evidence.csv) contains all 1,269 contributions from earlier sales at the selected pairs. Each row gives the test and earlier IDs, a local rank from 1 to 5, earlier period, distance in millimetres and price. The flags identify the first five sales and the first sale at each pair. A historical sale can contribute to multiple tests. The rank has no meaning across test cases.
* [summary.csv](summary.csv) contains the five settings, primary date groups and seen/unseen groups. Repeated counts tests with fewer than k coordinate pairs in the first k sales. Columns ending in pair_mae give each test pair one vote. Delta compares each rule with sales in the same row. Changed compares estimates. Lower, equal and higher compare absolute errors.

## Limits

Location alone ignores age, condition, transport access and other attributes. Repeated coordinates may reflect rounding or different units in a building. The file cannot establish duplicate records, parcel identity or independence. Historical tests share earlier observations. No claim about statistical significance, causal effects, appraisal quality, present values, another country or production AI follows. The [plan](PLAN.md) was saved locally before calculating results, without external registration. Prepared with AI assistance and no independent review.
