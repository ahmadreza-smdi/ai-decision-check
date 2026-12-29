# Does 97% document AI accuracy mean 97% of files passed?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

**DocuPipe high averaged 97.02% across 72 files. It earned full credit on 31.** Gemini 3.5 Flash averaged 72.98% and earned full credit on 32. The latter also had seven failed runs, all counted as zero. Neither average tells you how many files you can process without review.

[Download the offline comparison](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/document-scores-v1.0.0/Samadi-Document-Scores.html) · [Source, tables and tests](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/document-scores-v1.0.0/Samadi-Document-Scores-1.0.zip) · [Method](METHOD.md) · [Original scores](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/summary.csv)

[How many files passed at 95%?](https://a-samadi.com/studies/ai-document-accuracy/) The answer changes with the minimum. In a [separate replay](../document-fallback/README.md), switching only on a reported failure gained seven passes at 95% and none at full credit.

## Which files made the difference?

Imagine a supplier shows you a single accuracy figure. Ask for the score on each file and for the rule that makes it pass. Then ask which files would change sides if you switched suppliers.

| At full credit | Files |
|---|---:|
| Both configurations | 25 |
| Only DocuPipe high | 6 |
| Only Gemini 3.5 Flash | 7 |
| Neither | 34 |

The counts differ by one, but **13 documents change status**. If the agreed cutoff is 99% instead, DocuPipe high leads 40 to 34. Try both settings in the reader. Choose *One system only* to inspect the IDs behind each difference.

A cutoff is a question you ask of a scored test set. When a new invoice arrives, you normally do not know the correct values yet. A high score can also hide a mistake in a critical field. Test those fields separately.

## How often does the order reverse?

I compared all 45 pairs of the ten configurations in [DocuBench v0.2.0](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/summary.csv). Each row shows how often the configuration with the higher average had more, the same number or fewer documents at the chosen mark.

| Minimum score | More files | Tie | Fewer files |
|---|---:|---:|---:|
| 90% | 41 | 1 | 3 |
| 95% | 40 | 0 | 5 |
| 99% | 37 | 1 | 7 |
| 100% | 35 | 0 | 10 |

Seven of the ten reversals at full credit involve Gemini. The widest gap was 13 files. Reducto standard had the higher average and earned full credit on 19 files, compared with 32 for Gemini. These are comparisons of published configurations on the same small set. They are not independent trials.

## All 72 documents, including zeros

Each entry after the average is a file count. Full credit means a score of exactly 1 under the [published scoring rules](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/docs/scoring.md). The source normalizes values and tests selected fields. Individual documents carry equal weight in the mean.

| Published configuration | Average | ≥90% | ≥95% | ≥99% | 100% | Zeros |
|---|---:|---:|---:|---:|---:|---:|
| DocuPipe high | 97.02% | 65 | 62 | 40 | 31 | 0 |
| DocuPipe standard | 96.14% | 63 | 58 | 37 | 30 | 0 |
| Claude Sonnet 5 (direct) | 91.73% | 56 | 44 | 32 | 28 | 0 |
| Reducto Deep Extract | 89.38% | 49 | 41 | 28 | 27 | 0 |
| Reducto standard | 81.11% | 45 | 39 | 22 | 19 | 2 |
| Extend | 80.28% | 41 | 32 | 24 | 22 | 0 |
| GPT-5.5 (direct) | 76.48% | 41 | 37 | 24 | 23 | 9 |
| Gemini 3.5 Flash (direct) | 72.98% | 46 | 40 | 34 | 32 | 7 |
| Pulse AI | 70.95% | 38 | 26 | 18 | 17 | 6 |
| Unstructured | 67.67% | 31 | 29 | 16 | 13 | 5 |

[All 180 comparisons](pairs.csv) · [Zero-score records](zero-status.csv) · [Original score file](docubench.csv) · [Summary](systems.csv)

## Try a supplier’s numbers

Open the downloaded HTML file locally, select **Test my scores** and use one anonymized ID per row. The reader works offline. You can also run the [Python calculation](document_scores.py) with your own CSV. See [the example and tests](METHOD.md#use-scores-from-your-own-test).

1. Agree on the scoring rule and any critical fields before the trial.
2. Keep the same files on both sides. Record failed attempts and agree on how to score them.
3. Inspect the disagreements. Check some files where both systems passed against an independent answer key.

## Cite the analysis and the original data

[Ahmadreza Samadi, Document AI accuracy vs full credit on 72 files, v1.0.0](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/document-scores-v1.0.0) · [RIS](citation.ris) · [BibTeX](citation.bib)

Uri Merhav and Nitai Dean, [DocuBench v0.2.0](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/summary.csv), 2026. Results licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I calculated counts, paired differences and sensitivity to omitting one document from the published results. DocuPipe created the benchmark and participates in it. The selected files do not represent any particular workplace. No models were run for this analysis. Prepared with AI assistance.
