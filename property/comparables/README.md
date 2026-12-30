# Do five comparable sales represent five locations?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Business AI evaluation · [فارسی](README.fa.md) · [العربية](README.ar.md)

**In 111 of 157 historical valuation tests, the five nearest earlier sales covered fewer than five distinct coordinate pairs.** In 26 tests all five shared a single pair. Repeated coordinates alone cannot establish duplicate transactions or identify buildings.

[Download the offline reader](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/comparable-sales-v1.0.0/Samadi-Comparable-Sales.html) · [Get the complete study](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/comparable-sales-v1.0.0/Samadi-Comparable-Sales-1.0.zip) · [Read the method](METHOD.md)

## Which transactions support an estimate?

Open the HTML file and select sale **12**. The first five sales all sat at its recorded location. Keeping one sale per location introduced four more locations and more than doubled the absolute error. Now choose **340**. This time the error fell. Both examples were selected after analysis. You can inspect every test.

| Test | Recorded | Nearest five sales | One per location | Median at each location |
|---|---:|---:|---:|---:|
| 12 | 58.10 | 53.50 | 47.90 | 52.65 |
| 340 | 50.40 | 51.70 | 51.40 | 51.40 |
| Mean absolute error across 157 tests | — | 6.01 | 6.81 | 6.61 |

Prices and errors are in units of 10,000 New Taiwan dollars per ping (about 3.3 m²). Each rule takes the median of five inputs. The second keeps the latest earlier sale per coordinate pair and the third uses all earlier prices at each of those same five pairs.

## Should a property valuation system limit sales per location?

In this sample, the one-sale rule reduced absolute error in **28** tests, increased it in **52** and left it unchanged in **77**. At the 77 test sales with prior history at the same coordinates, mean absolute error rose from 4.87 to 6.65. At the other 80, it fell slightly from 7.11 to 6.96. Ask for both breakdowns before adopting a rule. The two counts of 77 describe different things.

The nearest neighbors here are chosen by distance alone. Each test uses only earlier date groups from I-Cheng Yeh’s [Real Estate Valuation data](https://doi.org/10.24432/C5J30W) for Sindian, Taiwan. These simple rules ignore age, condition and other attributes. No commercial automated valuation model or current property price is evaluated.

[All estimates](cases.csv) · [Sales behind each estimate](evidence.csv) · [Sensitivity results](summary.csv) · [Code](study.py) · [Plan](PLAN.md) · [Source and citation](SOURCES.md)

Analysis by Ahmadreza Samadi with AI assistance, without external review. Derived data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
