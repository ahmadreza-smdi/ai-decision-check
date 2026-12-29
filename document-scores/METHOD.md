# From a document score to a count of documents

Ahmadreza Samadi · 29 December 2026 · [Analysis and reader v1.0.0](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/document-scores-v1.0.0)

## What I counted

I asked two questions of the same 72 files. Which configuration scored higher on average? Which reached a chosen mark on more of the files?

The source is [DocuBench v0.2.0](https://github.com/DocuPipe/DocuBench/tree/62566c81e84089f23bf93b6ba4cccc2ec32d2259) by Uri Merhav and Nitai Dean. DocuPipe publishes the benchmark and is among the suppliers it evaluates. These are ten configurations, some from the same supplier. I used published scores and did not run models, change labels or inspect the original documents.

- The source assigns a document score using the requested fields. Its [scoring rules](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/docs/scoring.md) normalize text, allow array items to match out of order and combine components by weight. A full score can still overlook errors outside the schema or distinctions removed by normalization.
- I dropped the final AGGREGATE line from the count. It is a check on the column means. I retained all 720 scores including zeros. Each file has equal weight in a configuration’s average. A mean of 97% does not mean 97% of files passed or 97% of all fields pooled across files were correct.
- I selected four cutoffs for the comparison. A file passes at a cutoff if its recorded score is **at least** that value. Full credit means exactly 1. No displayed rounding is used. The largest recorded score below 1 is about 0.99931.
- For each of 45 pairs and each cutoff I compared the direction of the difference in means with the direction of the difference in passing counts. A tie on either measure goes into a separate group. In [pairs.csv](pairs.csv), positive direction means A leads. The four counts refer to the same files in both columns.
- I calculated both directions again after leaving out each file in turn. These 72 overlapping subsets test sensitivity to one file. They are neither new trials nor a confidence interval. There are 12,960 comparisons after omissions.
- The example comparing DocuPipe high with Gemini 3.5 Flash was chosen after seeing the results. It compares the largest mean with the largest full-credit count. The planned largest count reversal is Reducto standard against Gemini 3.5 Flash. The first is a product mode and the second is a direct model configuration. These configurations need not have comparable costs or input handling.

## Inspect one file

In the [published CSV](docubench.csv), find `5ukZftw0`. The two entries for `docupipe_high` and `gemini` are approximately 0.96610 and 1. At full credit only the latter passes. At 95% both pass. The decision changes even though neither recorded output changed.

In the 100% row for this pair in [pairs.csv](pairs.csv), 25 files pass both configurations. Six pass only the first and seven only the second. The other 34 pass neither. Thus 31 versus 32 masks a different outcome on 13 documents. Removing any one of the seven that pass only the second produces a tie in counts. The other 65 omissions preserve the reversal.

Across all pairs, seven of the ten reversals at full credit involve Gemini. Removing that configuration leaves three reversals among 36 pairs. This follow-up illustrates how the same configuration can affect many pairs. The 45 comparisons are dependent. Their proportions do not estimate the odds of seeing a reversal at work.

## What a zero means

After computing the results, I checked the [29 zero-score records](zero-status.csv) in the published output files. The sheet includes the document ID, configuration, top-level status, whether the data field was an empty object, source link and Git blob ID. Seven Gemini records say `failed` and contain an empty data object. Nine GPT records say `ok`. Thirteen other records have no top-level status recorded. Configurations use different reporting conventions. An omitted status tells us nothing about whether a particular call failed. Do not compare these counts as service reliability rates.

## Reproduce the tables

Use Python 3.10 or later in the extracted folder. The first three commands work offline with the standard library. The source CSV must retain its original LF line endings.

```sh
python3 -m unittest -v
python3 document_scores.py
python3 document_scores.py --view pairs
```

The tests compare output with [systems.csv](systems.csv) and [pairs.csv](pairs.csv). The calculation uses fractions built from the decimal strings. The optional second implementation uses decimal arithmetic and explicitly rebuilds each reduced set. Save the original [summary.json](https://raw.githubusercontent.com/DocuPipe/DocuBench/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/summary.json) without modifying it. Then run the following command.

```sh
python3 verify_summary.py summary.json
```

Both implementations check the source file digest. Results and printed means agree with the source aggregates within 0.00000000000001 before display rounding. Both input formats come from the same publisher. This checks our arithmetic only.

## Use scores from your own test

Choose minimum requirements and flag critical errors **before** comparing systems. Put the same anonymous ID on each row. Use a single agreed scoring method and keep the original precision. Keep failed attempts visible under an explicit scoring rule. A missing result and a verified zero are different facts.

```csv
doc_id,A,B
x1,0.99,1
x2,0.99,1
x3,0.99,1
x4,0.99,0.5
```

This fictional example gives A the higher mean, 99% versus 87.5%. At full credit B leads three to zero. At 99% A leads four to three. Save your data in a separate file and run these commands.

```sh
python3 document_scores.py --input trial.csv
python3 document_scores.py --input trial.csv --view pairs
```

The command accepts 2–5000 rows and 2–20 score columns. The offline HTML reader uses exactly two columns named A and B. Use plain comma-separated text without quotes, totals or blank cells. Each label or case-sensitive ID starts with a Latin letter or digit and may contain letters, numbers, underscores, dots or hyphens up to 63 characters. Use 0 through 1 with up to 20 decimal places. The CSV export includes the cutoff and a result column for review. To run it as a new trial, keep only the ID and scores and rename the columns as needed.

Never put customer records, document contents or confidential identifiers in a demonstration. The reader processes the pasted rows locally. Scoring needs reference answers. A live queue would need a separate way to identify problems and independent checks of its errors.

## Credit and scope

Cite [Ahmadreza Samadi’s analysis](citation.ris) and also **Uri Merhav and Nitai Dean, DocuBench v0.2.0 (2026)**, [repository](https://github.com/DocuPipe/DocuBench/tree/62566c81e84089f23bf93b6ba4cccc2ec32d2259), [source citation](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/CITATION.cff). The [publisher’s license](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/LICENSE) assigns the extraction results to [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The file [docubench.csv](docubench.csv) is an unchanged copy of [results/summary.csv](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/summary.csv). The reader embeds the 72 records, omitting the aggregate row. The count tables, pair comparisons and status extracts are derived from those credited results. No source documents are redistributed.

The [dataset limitations](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/docs/limitations.md) apply. These are selected difficult examples. Costs, latency, safety, commercial performance and acceptable human review policies are outside this calculation. Prepared with AI assistance. No independent review or endorsement is claimed.
