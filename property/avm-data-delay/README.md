# AVM accuracy when recent sale prices arrive late

**Ahmadreza Samadi tested a simple automated valuation model on 157 historical sales in Taiwan. Withholding the latest group of earlier sales changed 57 estimates.**

**[Download the interactive tool](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/avm-data-delay-v1.0.0/Samadi-AVM-Data-Delay.html)** · [Complete study (ZIP)](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/avm-data-delay-v1.0.0/Samadi-AVM-Data-Delay-1.0.zip) · [فارسی](README.fa.md) · [العربية](README.ar.md) · [Reproduce the study](METHOD.md)

Save the HTML file and open it locally. Choose English at the top. The 157 cases work offline.

**Try sale 167. If one price changes, will the median still be 69.7?**

Four prices stay fixed. They are 44.3, 47.1, 70.1 and 71.0. The fifth was 69.7. Its replacement is 53.7.

<details>
<summary>Reveal the result for sale 167</summary>

The median falls to 53.7. The recorded unit price was 73.6. The absolute percentage error rises from 5.30% to 27.04%. The arrival delay is hypothetical.

</details>

## Does an earlier sale belong in an AVM test?

An automated valuation model (AVM) estimates a property value from recorded information. This one takes the middle price of the five nearest eligible sales. An earlier transaction can inform the estimate only if its price was available at prediction time. Ask for the date of the transaction and the first time that version of its price reached the system.

In the test for sale 167, four of the five nearest transactions stayed the same. Sale 380 dropped out. Sale 349 took its place. The middle price moved from 69.7 to 53.7 against a recorded unit price of 73.6.

| Sale ID | Recorded | Baseline | Delayed | Error before | Error after |
|---|---:|---:|---:|---:|---:|
| 167 | 73.6 | 69.7 | 53.7 | 5.30% | 27.04% |
| 345 | 41.2 | 31.1 | 35.6 | 24.51% | 13.59% |
| 65 | 25.3 | 23.0 | 23.0 | 9.09% | 9.09% |

Sale 345 got closer. Sale 65 traded one input for another with no change in its middle price. Figures are in 10,000 New Taiwan dollars per ping, about 3.3 m². Error is the absolute gap divided by the recorded unit price.

## Can the error count stay the same while the cases change?

Yes. Set the cutoff to 30%. There are 17 large errors both ways. Two cases move in and two move out. The four IDs are 213, 280, 324, 380.

At the original 20% cutoff, five move in and one moves out. The count rises from 37 to 41. Across all cases, 85 sets of five changed. The error grew on 32 estimates and shrank on 25. [Case rows](cases.csv) · [Cutoffs, date groups and tie checks](sensitivity.csv).

## AVM vs appraisal — which is more accurate?

The data include transaction prices and no human appraisals. The exercise tests sensitivity to missing recent data in a median of five earlier sales. It cannot say which method is more accurate. The delay is hypothetical. Actual availability times are unknown.

### How do you compare an AVM with an appraiser on the same homes?

In this [separate fictional exercise](fictional-pairs.csv), both receive the same five files at the same time. The AVM returns two estimates with a mean absolute error of 7 units. The appraiser returns five with a mean absolute error of 16 units. It looks like the AVM was closer. On A and B, the only files they both priced, the appraiser averages 6 units of absolute error and is closer on each. There are no automated estimates to score on C, D or E.

Ask for the same property IDs, valuation date, information cutoff and outcome definition. Report how many estimates each side supplied, then compare errors on shared cases. Track what happened to the remaining files separately.

[Try the timing check](METHOD.md#use-actual-timestamps-when-they-exist) with a fictional log. One input arrives too late for one prediction and in time for the next. To practice other business decisions, open [Eight Business AI Decisions](https://github.com/ahmadreza-smdi/business-ai-decisions/releases/tag/v1.0.1).

## Sources

Ahmadreza Samadi · 1 January 2027 · Exploratory study with AI assistance, pending independent review. The [earlier study](https://github.com/ahmadreza-smdi/ai-decision-check/tree/comparable-sales-v1.0.0/property/comparables) supplies the baseline. This follow-up regroups earlier sales and recalculates estimates and errors from I-Cheng Yeh’s [Real Estate Valuation](https://doi.org/10.24432/C5J30W), UCI, 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Analysis design](DESIGN.md) · [Citation](CITATION.cff)
