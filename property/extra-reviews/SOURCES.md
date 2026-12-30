# Sources and reuse

[Ahmadreza Samadi](https://a-samadi.com/about.html) (2026). *Which property estimates should get the next 16 human reviews?* Version 1.0.0. [Notebook](extra-reviews.ipynb) · [BibTeX](citation.bib) · [RIS](citation.ris)

**Credit the original data separately.** I-Cheng Yeh (2018). [Real Estate Valuation](https://doi.org/10.24432/C5J30W). UCI Machine Learning Repository. [Source record](https://archive.ics.uci.edu/dataset/477/real+estate+valuation+data+set). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The [earlier study](https://github.com/ahmadreza-smdi/ai-decision-check/tree/valuation-review-v1.0.0/property/review) ranked 157 test sales from four periods using 414 historical sales in Sindian, New Taipei City, Taiwan. It provides the [source scores and outcomes](https://github.com/ahmadreza-smdi/ai-decision-check/blob/valuation-review-v1.0.0/property/review/trace.csv). The [case file](https://a-samadi.com/tools/compare-review-queues/review-capacity.csv) was copied unchanged from the comparison of two separate expansions. Its SHA-256 digest is a4a928957b858391b29192c9931d5215099a3d9edaf857ff05f09ce78bbc39ec.

For this follow-up, I held the earlier choices fixed, re-ranked the unselected files, calculated additional errors and overlaps, and enumerated the distribution for random draws. The notebook embeds the six required input columns. The original workbook is excluded. The code is under the [MIT licence](LICENSE). Data and derived tables, including those in the notebook, are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit I-Cheng Yeh for the original data and Ahmadreza Samadi for the analysis. No endorsement is implied.

This work was prepared with AI assistance. There was no independent review. The [plan](PLAN.md) records which outcomes were already known before computing this example.
