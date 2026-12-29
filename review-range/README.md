# How many AI agent runs could contain a tool error?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

A supplier reports **280 tool errors** in 2,757 calls. How many conversations would you need to open to inspect every error? In this retail simulation, the call counts let us narrow the answer to **66 through 280 runs**. Restoring the error flags shows **236**. Each run represents one conversation.

[Compare the observed rates](https://a-samadi.com/tools/ai-tool-error-rate/) · [Get the SQL](review_range.sql) · [Run the Python checker](review_range.py) · [See the six actions](ranges.csv)

## Ask for one more column

Start with the [call histogram](calls.csv). A supplier can share this without sending messages or customer details. There were 1,607 runs that requested an order change. Another 217 had no such call.

| What the buyer can see | Error replies | Runs with an error |
|---|---:|---:|
| Call histogram and a tool error rate rounded to 10.2% | 280–282 | 66–282 |
| Same histogram and the exact error count | 280 | 66–280 |
| Exact error count for each run | 280 | 236 |

If the supplier can add just one number, ask for **the count of distinct runs with a flagged reply**. If the team has time to inspect 240 runs, the middle row leaves the decision open. With the last row, all 236 fit and four slots remain. The 240 slots are hypothetical.

## Why is the lower limit 66?

Put errors in the longest runs first. One run had six calls and 14 had five each. That gives 76 possible slots. Add the next 50 runs with four calls each and the longest 65 runs can hold only 276 errors. One more four-call run makes room for 280. For the upper limit, put one error in each of 280 separate runs.

These limits hold the number of calls in each run fixed and allow any call to carry a flag. They describe what can be deduced from the disclosed counts. The calculation does not assume the tool could actually replay every arrangement. A flag can accompany a correct refusal.

## How to check a supplier report

Use one row per distinct call count. For example, 885 rows with one call each become the single line `1,885` in [calls.csv](calls.csv). A run must have at least one eligible call. Check for duplicate calls and missing replies before counting. Use one Boolean error flag per call. Combine only calls drawn from the same time window and tool scope.

From this directory, run Python 3.10 or later. No installation or network connection is needed beyond Python.

```sh
python3 review_range.py --csv calls.csv --errors 280
python3 review_range.py --csv calls.csv --rate 10.2
python3 reproduce.py
python3 -m unittest -v
```

The first two commands use aggregate counts. For a displayed percentage, the second assumes rounding to the nearest tenth with exact ties rounded up. For 10.2%, the underlying rate must be at least 10.15% and less than 10.25%. Use the exact count if the supplier truncates, averages separate rates or reports a different precision. The last two commands require the adjacent [coded runs](../tool-errors/runs.csv) in this repository.

[SQLite query](review_range.sql) · Run as written in SQLite 3.25 or later. For your own data replace the two values lists with the histogram and the exact number of errors. Read the status column first. The SQL example accepts positive integers up to one million in either histogram column. The Python CSV accepts up to nine digits.

## What changes by action?

| Action | Calls | Runs with calls | Errors | Fewest runs | Observed | Most runs |
|---|---:|---:|---:|---:|---:|---:|
| All order changes | 2757 | 1607 | 280 | 66 | 236 | 280 |
| Exchange | 619 | 499 | 113 | 49 | 107 | 113 |
| Change items | 649 | 556 | 92 | 38 | 67 | 92 |
| Return | 719 | 524 | 69 | 23 | 64 | 69 |
| Cancel | 434 | 329 | 1 | 1 | 1 | 1 |
| Change address | 318 | 263 | 3 | 1 | 2 | 3 |
| Change payment | 18 | 18 | 2 | 2 | 2 | 2 |

Read each row separately. One conversation can request different changes. Seven runs had errors in two categories. The combined observation counts each run once. Only 18 calls involved payment changes. These figures do not rank tools.

[Source analysis](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/tool-errors-v1.0.0) · [Definitions and upstream credits](https://github.com/ahmadreza-smdi/ai-decision-check/blob/tool-errors-v1.0.0/tool-errors/METHOD.md) · [Call and run rates](https://a-samadi.com/tools/ai-tool-error-rate/)

This follow-up uses the same 1,824 simulated retail runs from the June 2025 τ²-bench archive. Four configurations repeated 114 tasks four times each. No customer harm, production failure rate or human review time was measured. Prepared with AI assistance, without independent review.
