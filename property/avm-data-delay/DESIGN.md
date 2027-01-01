# Could the model have used that sale yet?

Ahmadreza Samadi · 1 January 2027 · Exploratory follow-up with AI assistance

## What we knew before the new comparison

The published five-sale study and the review study used 157 targets in the final four date groups of I-Cheng Yeh’s Real Estate Valuation data. The five-sale baseline had 37 errors at or above 20% of recorded unit price. I have seen those studies and individual examples. This local design fixes the new comparison before calculating the delayed estimates. There was no independent registration or review.

## Primary test

Keep every target, coordinate, target price and rule constant. Baseline for a sale in group t uses every sale in groups strictly before t. The delayed version also removes all of group t−1. Never include a sale from the target group. Use the same rule as the published study. Rank by great-circle distance rounded to millimetres, then more recent date group, then lower original ID. Predict the median unit price of five nearest eligible sales. An error is large when 5 × the absolute gap is at least the recorded price. Count before rounding.

Report the number of targets with a changed set of five, changed estimate and changed large-error flag. Count both directions separately. Include changes in absolute error, mean absolute error, and group results. Include a second sensitivity that removes the two most recent earlier groups. Repeat with the ID tie-break reversed and at cutoffs of 10% and 30%. Do not select a threshold to maximize the difference. Compare every baseline ID list, estimate and recorded price to the previous study.

## Limits

Dates are coarse codes. Availability timestamps are absent. The delays are counterfactual exclusions, with no inference about actual publication lags, day counts or how records arrive. A price comparison can be scored only after observing the sale. Changes in the retrospective error flag do not describe a prospective review queue. This is a simple baseline with no observations of appraisers or vendor performance. No market forecast, appraisal, purchase recommendation or general population inference follows.
