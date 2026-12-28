# Can spending history improve a repeat purchase shortlist?

**Ahmadreza Samadi · 29 December 2026 · Analysis choices before reading the workbook**

Source: Daqing Chen, Online Retail (2015), UCI Machine Learning Repository, https://doi.org/10.24432/C5BW33. One historical UK online retailer. Analyse gross positive records only. Do not treat this as observed campaign results, company data or individual marketing advice.

## The decision

A buyer can examine 100 cases at a time. Does including spend in a simple model select more customer IDs with a later purchase than using timing and frequency alone? Compare both with two transparent rules. A later purchase means at least one qualifying invoice in the following 28 days, including purchases that might subsequently be reversed. There is no treatment or contact. Do not claim uplift, incremental revenue, generalization to another retailer or an effect from contacting a person.

## Protocol

- Use ten consecutive 28-day target windows ending just before 1 December 2011. The first six train both models. Fit once before scoring the last four. For each cutoff, features use only the preceding 84 calendar days. Include each customer ID with a qualifying record in that lookback once per cutoff. Repeat IDs across cutoffs are allowed. Earlier test events may feed later features, as they would in a rolling operation. Never use a later record to fit a model.
- Qualifying lines have a recorded customer ID, a nonempty invoice number that does not start with C, a positive quantity and a positive unit price. Work in the recorded calendar, count distinct dates rather than invoices or rows for frequency and sum quantity times price across qualifying lines for gross value. Retain repeated lines as supplied. No attempt to identify people, link refunds or estimate net merchandise value.
- Define R as calendar days since the last qualifying record measured from the cutoff date. F counts qualifying purchase days. M is gross value in pounds. Use log(1 + x) for each, standardized on the stacked training rows using population standard deviations. Fit binary logistic regression by minimizing summed log loss plus one half of the sum of squared slopes, with an unpenalized intercept. Compare RF with RFM. Use no ID features, outcome weighting, model selection or threshold tuning.
- Rank a shortlist by descending predicted score. For the two rules, rank by lowest R first, or highest F then lowest R. Treat ties uniformly at the boundary, assigning the fraction of tied slots to every tied case. Round model linear predictors to 10 decimal places before identifying ties. Report expected hits among the first 100 and how often the lists select different IDs, plus the total for four windows. For comparing fractional lists use half the sum of absolute differences in selection weights. For reference also run 50 and 200 slots. Show every period including losses. Report the eligible count and base return rate. Never treat repeated customer windows as independent observations.
- Check time boundaries, training cutoffs, tie handling, row filters, aggregate sums and comparisons against a separate implementation. Report source or protocol deviations. Publish aggregate tables, executable analysis, source attribution and limitations. Exclude source rows, customer profiles, raw predictions and IDs.
