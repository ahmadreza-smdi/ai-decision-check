# Which property estimates should get the next 16 human reviews?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [فارسی](README.fa.md) · [العربية](README.ar.md) · 30 December 2026

**The first 29 files were already chosen.** With 16 more places, continuing by distance put 2 additional large errors in the review queue. Changing to price range for the new places put 5 there. Both options cost 45 places in total. The second option traded away two large errors to include five different ones.

[Read the worked Jupyter notebook](extra-reviews.ipynb) · [Download notebook, Python, data and tests](https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/main/property/extra-reviews/Samadi-Extra-Reviews-1.0.zip) · [Results by period](results.csv)

## Why did the earlier comparison say six?

In the [earlier comparison](https://a-samadi.com/writing/property-data-enrichment.html#more-reviews), each rule chose its own first 29. The price-range list began with 9 large errors and added 6. Here, if the team has already selected the first 29 by distance, the price-range rule must skip those files. That leaves a different set of candidates.

| First 29 | Rule for the next 16 | Initial errors | Extra errors | In all 45 | Outside |
|---|---|---:|---:|---:|---:|
| Distance | Distance | 13 | 2 | 15 | 22 |
| Distance | Price range | 13 | 5 | 18 | 19 |
| Price range | Price range | 9 | 6 | 15 | 22 |
| Price range | Distance | 9 | 8 | 17 | 20 |

I used 157 historical sales in Taiwan. Each unit price estimate was the median of the five nearest earlier sales. A large error was an absolute gap of at least 20% of the recorded unit price. There were 37. Distance gives priority to the farthest fifth neighbour. Price range gives priority to the largest gap between the highest and lowest prices of those five sales.

**Follow one file.** For sale 221 the estimate was 47.10 and the recorded price was 78.30 in the same units. It ranked 14th by distance and first by price range in its period. With five places taken by distance and three to add, continuing misses it. Changing the ranking includes it. [Inspect the case](review-capacity.csv) and [the actual selections](files.csv).

## Try it on your own queues

Open the notebook locally or extract the ZIP. Run the first code cell with two ordered lists of the same anonymous IDs, the IDs already chosen and the number of new places. It skips prior choices and rejects mismatched lists. Only use complete outcomes for the retrospective score. Unknown outcomes need a [separate comparison](https://github.com/ahmadreza-smdi/ai-decision-check/tree/review-switch-v1.0.0/review-switch).

With Python 3.10+ and the standard library, run **python3 extra.py** and **python3 -m unittest -v** inside the extracted folder. The notebook runs on its own in a Python notebook environment and includes saved outputs.

The calculation holds estimates fixed and treats each file as one place. It measures selection. It cannot say which errors a person would correct, what a review costs or how the rules would perform elsewhere. These outcomes were already known. Analysis with AI assistance, without independent review.

[Method and sensitivity](METHOD.md) · [Analysis plan](PLAN.md) · [Sources](SOURCES.md) · [RIS](citation.ris) · [BibTeX](citation.bib)

Adapted from I-Cheng Yeh (2018), [Real Estate Valuation](https://doi.org/10.24432/C5J30W), UCI. Data and derived tables under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
