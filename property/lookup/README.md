# When should a reviewer stop checking AI property matches?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 30 December 2026 · [فارسی](https://a-samadi.com/fa/studies/ai-property-id-search/#lookup) · [العربية](https://a-samadi.com/ar/studies/ai-property-id-search/#lookup)

Checking up to six results instead of ten saved 27 minutes and 10 seconds across 900 fictional Persian property searches. **It also slowed down 87 of those searches.** The median change was zero. In this example a reviewer compares each suggested ID in five seconds and needs a minute to retrieve the record if the shortlist fails.

[Read the two-page brief in Persian and English](Samadi-Property-Search.pdf) · [Try your own times and pay rate](https://a-samadi.com/studies/ai-property-id-search/Samadi-Property-Review-1.0.zip) · [Inspect each search](by-request.csv)

## What happened to the 87?

A property ranked seventh is a useful test. With ten suggestions the reviewer stops at seven, after 35 seconds. With six suggestions the reviewer spends 30 seconds looking and then a minute opening the file. The shorter list adds 55 seconds. A property beyond rank ten needs a file lookup either way, so skipping four checks saves 20 seconds.

| Query language | Shorter limit vs ten | Faster with fewer | Same | Slower with fewer | Total time saved |
|---|---:|---:|---:|---:|---:|
| Persian | 6 | 288 | 525 | 87 | 1,630 s |
| Arabic | 3 | 346 | 381 | 173 | 4,400 s |

The table uses Western digits in both queries and catalogue, for example 357. Each language uses the same 900 IDs. These are paired comparisons on fictional roof labels from [one text model](../shortlist/Method.md). The model never inspected photos. The counts come from saved ranks. Nobody timed a reviewer.

## Can going straight to the file win?

For Persian queries, a six-result limit means 3,566 checks and 375 file lookups. At five seconds each plus one minute per file, the total is 40,330 seconds. If the remaining files take 100 seconds each, it rises to 55,330 seconds. Opening every file directly takes 54,000 seconds at an average of one minute. Measure the cases left over after search separately.

The shorter limits in the table were selected **after** comparing fixed limits from zero to ten under the starting assumptions. With native digits in the query and the same catalogue, zero was fastest in both languages. If a trusted identifier opens the record directly, start there. Test any policy on a new sample. The example assumes a correct ID check and successful file retrieval. It omits latency, human error, software fees and the actual appraisal decision.

## Reproduce the counts

From this folder in a checkout, use Python 3.10 or later. No additional packages are needed.

```sh
python3 review.py --check
python3 -m unittest -v
```

The [paired ranks](../shortlist/results/paired_ids.csv) come from the original study. The [44 options](review-lookup.csv) cover two languages, two digit formats and eleven limits. At zero, open every file. Otherwise read in rank order to the target or the limit, whichever comes first. Open the source file for each remaining miss. No tie affects the first ten. Positive seconds saved in the paired file favour the shorter list.

[Study and calculator](https://a-samadi.com/studies/ai-property-id-search/#lookup) · [Original study citation](../shortlist/citation.ris)

Prepared with AI assistance. No independent review.
