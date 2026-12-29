# Replaying a document extraction fallback

Ahmadreza Samadi · 29 December 2026 · [Version 1.0.0](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/document-fallback-v1.0.0) · [English](README.md) · [فارسی](README.fa.md) · [العربية](README.ar.md)

## Decision before grade

For each document, use the whole result of a second configuration if and only if the first record says `status = failed`. Otherwise keep the first output. The trigger never consults the score, correct answer, quality of the backup or a confidence estimate. The replay assumes the recorded status would be available to a caller. Check how your own API reports errors before applying this rule.

Grade the chosen output after making the decision. A score at least as large as the cutoff passes. Each document has equal weight. A zero remains a score even if a run failed. A high grade can still hide an error in a critical field.

## Reading the calculation

| First passes | Backup passes | Rule keeps first | Rule switches |
|---|---|---|---|
| Yes | Yes | both | both |
| Yes | No | kept | lost |
| No | Yes | missed | recovered |
| No | No | neither | neither |

Final passes equal initial passes plus recovered minus lost. If either result passes, a chooser with the answer key could select a passing result. This ceiling equals final passes plus missed plus lost. It gives no credit for combining fields. The backup-alone count uses all files. The number of switches measures hypothetical extra calls if both providers were available. All grades are observed on separate published runs.

For Gemini 3.5 Flash followed by DocuPipe high at 95%, the seven reported failures all gain a pass. Among 65 runs marked ok, 40 already pass and 25 fall short. The backup passes on 17 of those 25. For the other eight, both outputs fall short. The two configurations pass together on 38 files. Two pass only on Gemini. Therefore the four distinct counts are 40 for Gemini, 47 for the replay, 62 for DocuPipe high and 64 with perfect selection.

The 108 rows in [comparisons.csv](comparisons.csv) are three direct baselines, nine other configurations per baseline and four cutoffs. They reuse the same 72 documents. The 216 flags describe three runs per document. The study does not assume the remaining configurations expose comparable statuses, so they appear only as backups. Nine zero scores marked ok on GPT illustrate why using a score of zero as a substitute for a reported failure would change the experiment.

## Reproduce the results

Use Python 3.10 or later in this folder. No packages, credentials or network calls are needed for the analysis.

```sh
python3 -m unittest -v
python3 build_tables.py
python3 fallback.py
python3 fallback.py --all > reproduced.csv
python3 fallback.py --detail > lead.csv
python3 fallback.py --primary gpt --backup docupipe_high --cutoff 95
python3 fallback.py --input example.csv --detail
```

Compare the two new files with [comparisons.csv](comparisons.csv) and [decisions.csv](decisions.csv). For the independent calculation, supply [summary.json](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/summary.json) from revision `62566c81e84089f23bf93b6ba4cccc2ec32d2259`. To verify every original status as well, supply that revision’s results directory, with its published files and LF line endings. The second command reads the three directories gemini, gpt and claude5 and checks each file against the Git blob identifier in [statuses.csv](statuses.csv).

```sh
python3 verify.py /path/to/DocuBench/results/summary.json
python3 verify.py /path/to/DocuBench/results
```

## Bring a trigger from your own trial

Use one row per file. Use anonymous IDs starting with an English letter or digit, then letters, digits, periods, underscores or hyphens, at most 63 characters. Use 1 to 5,000 complete pairs. Use decimal scores between 0 and 1, up to 20 decimal places. Keep the header and English digits as shown. Set switch to 1 if your frozen rule selected the backup, otherwise 0. Keep failed attempts. Do not treat unknown or absent grades as zero. No quoted fields, spaces, extra columns or totals.

```csv
doc_id,first,backup,switch
demo1,0.84,0.99,1
demo2,0.98,0.73,1
```

The [six fictional rows](example.csv) demonstrate all six outcomes. The reader exports the displayed rows, decisions, cutoff and configuration names. It does not send rows anywhere. Keep input files and exports private.

If you only tested the backup on flagged files, the other backup scores are missing. You cannot measure the missed opportunities on those rows. This paired test requires both grades on every file. For your own trial, choose a representative group before seeing results, freeze the rule, score both outputs independently and reserve fresh files for checking any revised rule.

## Evidence and limits

[Original summary CSV](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/summary.csv) · [Scoring rules](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/docs/scoring.md) · [Limitations](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/docs/limitations.md) · [Source authors](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/CITATION.cff) · [Pass rate calculation](https://a-samadi.com/studies/ai-document-accuracy/)

The unchanged [score file](docubench.csv) comes from DocuBench v0.2.0 by Uri Merhav and Nitai Dean. I extracted IDs, run statuses and public blob identifiers from the published results. I calculated the replay, wrote the comparison software and added a fictional trial with AI assistance. The benchmark results are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite the source data separately from this analysis. No endorsement is implied.

This is an exploratory follow-up to the [earlier paired comparison](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/document-scores-v1.0.0). The scores and some failure counts were already known when I chose the example. All cutoffs are illustrative. DocuPipe publishes the benchmark and participates. The files are deliberately difficult and the scorer covers selected fields. No live routing policy was tested. A different run, document mix or validation rule could change the result. There was no independent review.
