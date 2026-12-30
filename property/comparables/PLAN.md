# Do five nearby sales represent five locations?

Ahmadreza Samadi · 30 December 2026 · Local analysis plan

I read the UCI description of I-Cheng Yeh’s Real Estate Valuation data (414 records from Sindian District, New Taipei City). I chose this question because a reader evaluating a property search can count transactions without knowing how many locations they represent. I have not looked at row values or computed these comparisons. This is a local plan without independent registration.

## Primary comparison

Order the distinct transaction date codes in the file. Test on every row in the last four codes. For each test row, use only sales with a strictly earlier date code, including earlier test periods once they are past. Never use sales from the same period. Treat codes as ordered groups, without inferring the exact day or when the data became available.

Use three simple nearest-neighbor rules. All predict the median of five numbers, and all use the same test rows.

1. Sales. Take the five nearest earlier sales. Break distance ties by preferring the later sale date code, then the smaller original row ID.
2. Locations. Take one sale at each of the five nearest distinct coordinate pairs. Use the same order as in rule one, retaining only the first at each pair.
3. Location medians. Use the same five pairs as rule two. At each pair, use the median unit price of all its earlier sales.

Use the coordinates as recorded, with no clustering or address inference. Rank by spherical great-circle distance rounded to the nearest millimeter using a 6,371 km sphere. Coordinates can repeat without any transaction being a duplicate. Different pairs need not be independent.

Count how often rule one selects fewer than five distinct pairs. For rule two relative to rule one, report changes to predictions and mean absolute unit-price error, including how often absolute error falls, rises or stays equal. Show the full counts even if there is no improvement. Report rule three as a secondary comparison. Also show counts and losses by period and whether the test coordinate already appeared. Prices use UCI’s unit of 10,000 New Taiwan dollars per ping.

## Sensitivity checks

Repeat at three and seven neighbors, break remaining ties using descending ID at five, and exclude all of the test coordinate's prior sales at five. Give each test coordinate equal weight in a separate summary of the primary trial. In each setting report the same base rows or disclose missing coverage. Select illustrations after seeing results and label them as examples.

The exercise tests how a rule selects evidence. It ignores house age, condition, transport access and other property attributes. No product, appraiser, market outside this sample or live deployment is evaluated. There is no inference of causal impact or independent observations.
