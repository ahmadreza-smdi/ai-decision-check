# How to reproduce the AVM comparison

Ahmadreza Samadi · Version 1.0.0 · 1 January 2027

[Result](README.md) · [Design before calculating delays](DESIGN.md) · [157 cases](cases.csv) · [60 comparisons](sensitivity.csv)

## Historical data

I-Cheng Yeh (2018), [Real Estate Valuation](https://doi.org/10.24432/C5J30W), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The 414 records come from Sindian District, New Taipei City, Taiwan. Prices are per ping, approximately 3.3 m², in units of 10,000 New Taiwan dollars. Do not interpret them as total transaction amounts.

Ahmadreza Samadi’s [earlier five-sale analysis](https://github.com/ahmadreza-smdi/ai-decision-check/tree/comparable-sales-v1.0.0/property/comparables) defines the benchmark. This follow-up selected date codes, source IDs, unit prices and coordinate pairs, rebuilt the earlier benchmark, withheld date groups and computed paired errors. The derived tables and embedded data carry the same [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) attribution. Credit Yeh for the data and Samadi for the comparison. No endorsement is implied. Research and code prepared with AI assistance, pending independent review.

## From the original file

Use Python 3.10 or later. Supply the original [UCI ZIP](https://archive.ics.uci.edu/static/public/477/real+estate+valuation+data+set.zip) as a local file and substitute its path below. The package contains no downloaded workbook. These commands read locally and print to the terminal.

```sh
python3 -B replay.py /path/to/uci.zip
python3 -B replay.py /path/to/uci.zip --cases
python3 -B test_local.py /path/to/uci.zip
```

The first command recomputes all 60 comparisons. The second reconstructs the 157 primary cases. The last compares both tables to the saved CSVs and tests the time checker. Without a ZIP argument the table comparison is skipped. Use the unmodified archive, SHA-256 `aa437bdac3ca23200258a0a58d251c0af90651aeaf7c7a07aaa714f0f9f25e2c`. The primary cases are ordered by time group and sale ID. The input archive and embedded workbook are checked before parsing.

## Which records were available?

Order the 12 source date codes from earliest to latest, numbering them 1 to 12. The last four groups contain 29, 58, 47 and 23 targets. For a target in group *t*, keep rows with group strictly less than *t − d*. The baseline uses *d = 0*. Withholding the most recent group uses *d = 1*. The second scenario uses *d = 2*. Earlier targets become potential evidence for later ones under the same rule. No target can use its own group.

Compute great-circle distance on a sphere with radius 6,371 km, rounded to the nearest millimetre for repeatable sorting. This rounding does not describe the precision of the recorded coordinates. Prefer recent groups on ties, then low source ID. Reversing only the ID preference tests sensitivity to ties. Multiple sales can share coordinates. These are five transactions, with no requirement for five distinct locations. The median of their unit prices is the estimate.

Convert prices to tenths, allowing only the small binary representation residue in the spreadsheet. At cutoff *c*, count a large error when 100 times the absolute difference is at least *c* times the observed price. The display rounds to two decimal places. The test uses integers before rounding.

## Reading the files

- In [cases.csv](cases.csv), each pair of space-separated lists contains the IDs in distance order. The interactive view sorts the same five by price to show the median. T means date group. Selecting a different cutoff changes the error classification only.
- Each [sensitivity.csv](sensitivity.csv) row covers one delay, ID ordering, threshold and either one group or the entire sample. Mean absolute error is the average absolute gap in the original price units. Treat the all-group row separately. Never sum it with the four constituent groups.
- Each historical prediction was compared with the earlier saved study. A second calculation using a different workbook reader, three-dimensional chord lengths and separate sorting and scoring reproduced the results. This is a technical cross-check by the same project.
- Smaller errors can occur under longer delays. The 20% counts go from 37 at baseline to 41 after withholding one group and 38 after withholding two. This experiment provides no empirical publication delay, proof of model leakage, ranking of commercial tools or comparison with human appraisals.

## Use actual timestamps when they exist

[check_times.py](check_times.py) is a separate, local check for a buyer who has an input log. The historical data cannot answer when a value reached a model. [example.csv](example.csv) is fictional and unrelated to the Taiwan data.

```sh
python3 -B check_times.py example.csv
```

Supply a UTF-8 CSV with the exact six headers in the example. Use opaque IDs and the exact version the prediction consumed. Omit customer details. Use a single input system or give different versions separate keys when their arrival times differ.

| Field | Meaning |
|---|---|
| decision | One prediction ID |
| input_version | Stable ID of one exact input version used for that prediction |
| event_at | When the source event occurred |
| available_at | Earliest instant this version was available to the scoring system. Leave empty if unknown |
| predicted_at | Cutoff for inputs to this prediction |
| expected_inputs | Independent expected count for this prediction, repeated on every row |

Include seconds, an explicit offset such as +03:30 or Z, and up to six fractional digits. Versions must have consistent times. A version recorded as available before the event is rejected. A known event or arrival after prediction gives **late**. Missing rows, absent arrival times and equal instants give **unresolved** if no late input is already known. **Before** requires every declared input to have strictly earlier event and arrival times. If equal timestamps conceal ordering, retrieve a finer event log. Do not infer input timing from a date label alone.

The example flags decision A because input S2-v1 arrived one minute after prediction. Decision B used that same version one minute after it arrived. C lacks an arrival timestamp, D has an exact tie and E is missing an input row. Output identifies decision groups by first appearance and data records starting at one, excluding the header. Exit code 0 means all declared inputs precede prediction, 2 means review the output and 1 means invalid input. The supplied example is expected to return 2.

This check cannot detect an omitted decision, an understated expected count, an inaccurate source clock or evidence outside the supplied log. Reconcile decisions and counts against an independent source. It neither evaluates prediction quality nor proves which features a system actually used.
