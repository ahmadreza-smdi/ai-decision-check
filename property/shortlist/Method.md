# Reproduce the retrieval test

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [Study](README.md) · [Protocol](Protocol.md) · [Run your own test](Trial.md)

## Recalculate listing 357 without installing packages

Use the [interactive replay](Samadi-Listing-357.html) offline or run the following commands in this directory with Python 3.10 or later. The original study covers all 54 configurations. This smaller replay covers the two roof searches in Arabic and two in Persian with Western catalogue digits.

~~~sh
python3 -B replay.py --csv fresh_scores.csv
python3 -B compare_ids.py --csv fresh_pairs.csv
python3 -B -m unittest -v test_replay
~~~

The file contains the original model outputs for those four queries and both 900-listing catalogues. No model runs in the browser. [Python](replay.py) reads the same vectors, checks their digest and uses a separate summation to recompute the scores. Compare its ranks and scores with the browser CSV by language, query format and listing ID. The browser has one row per listing with two rankings. Python writes one row per listing per query. Original scores are rounded to seven decimal places before sorting.

To check the saved inputs against the full study, unpack the Base64 block with id `vectors` in the HTML. Each vector holds 384 little-endian float32 values. Zero-based rows 257 and 1157 from `ar.f32` come first, then rows 5400–6299 inclusive. Next come rows 257 and 2057 from `fa.f32`, then 5400–6299 inclusive. [Runtime record](runtime.json)

## Do matching totals represent the same records?

This follow-up was chosen after inspection. The conditional comparisons change the search limit as well as the query digits. The first search always gets ten results. For the second search, compare ten, 100 and the first list size that guarantees at least the original number of correct listings. Sort all 900 upper rank bounds for the second search. If the first search returned the correct record in N cases, use the Nth smallest upper bound. Several records can share that position.

[The calculation](compare_ids.py) reads all rankings and matches rows by the verified ID. It stops on a missing or repeated ID or a tie across a chosen boundary. Each group has 900 pairs. The [saved pairs](results/paired_ids.csv) use the same language, roof label and Western catalogue digits in both searches. For Arabic the second format is Arabic-Indic, for Persian it is extended Arabic-Indic. The browser computes the group counts from saved ranks, separately from its four listing 357 calculations.

| Text | Old limit | New limit | Before | After | Both | Lost | Gained | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Arabic | 10 | 105 | 554 | 554 | 447 | 107 | 107 | 239 |
| Persian | 10 | 122 | 612 | 613 | 471 | 141 | 142 | 146 |

To check how typical the example is, keep rows where before_worst is at most ten in each language. Sort after_worst and average the two middle entries. The medians are 29 for Arabic and 38 for Persian. Count the entries at or beyond the example rank of 762 or 506 respectively. Using after_best instead gives the same medians and counts. These descriptive checks were chosen after inspection.

The thresholds are specific to these fictional cases. They are unsuitable as general settings for a search service. All the calculations reuse one experiment.

## Reproduce the complete study

1. **Read one result.** Open [case357.csv](results/case357.csv) and select language ar, subject roof, catalogue ascii. Compare the rows for query ascii and arabic. In the [complete rankings](results/ranks.csv), each language, subject, query and catalogue combination has 900 rows. For a list size of ten, count rows with worst_rank at most ten. Compare the same source IDs in both sets. The [paired table](results/from_ascii_10.csv) includes all nine possible transitions among included, excluded and boundary tie.
2. **Recompute all scores.** Python 3.10+ with NumPy is required for this part. In the extracted directory use the commands below. The vectors in `vectors.zip` are the outputs for the fictional text only. The [full study ZIP](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/property-search-v1.0.0/Samadi-Property-Search-Study-1.0.zip) includes the original vector archive. Git source users can generate it as shown below. Repeating commands requires fresh output names.
3. **Rebuild the vectors.** The [model record](inputs.json) gives the exact local file names, checksums and upstream locations. The weights and tokenizer are excluded. The encoder accepts a local directory with both files. It never downloads them. Run `python3 -B encode.py LOCAL_MODEL fresh_vectors` with NumPy, tokenizers and onnxruntime. This ARM64 quantized model ran on the CPU. See the [environment and hashes](runtime.json). Use `python3 -B study.py fresh_vectors fresh_results` and compare the four CSV files by name. Other runtime builds and hardware can differ. Report those differences.

~~~sh
python3 -B study.py . rebuilt
python3 -B -m unittest -v test_trial
python3 -B trial.py new repeat
python3 -B reference.py repeat . fresh_return.csv
python3 -B trial.py score repeat fresh_return.csv
~~~

The four CSV files from `rebuilt` should match the files in `results` with the recorded environment. The benchmark result for the default trial is [example.json](example.json). File hashes include line endings. The scorer accepts returned rows in any order with a UTF-8 byte order mark or without one.

## What the columns mean

The [label generator](labels.py) defines Western digits (ascii), Arabic-Indic digits (arabic) and extended Arabic-Indic digits (persian). Each script name describes only the digits. Language controls the words. A user could type Western digits with Persian text. The three-digit restriction is deliberate. Do not apply these rules to general IDs.

The 24,300 short labels consist of 16,200 query strings and 8,100 listing strings. Reusing every query against three separate 900-listing catalogues produces 48,600 rankings. The same model saw all three languages. No statistical independence is assumed. These settings intentionally stress formatting and say nothing about prevalence.

Each vector file stores 8,100 rows of 384 little-endian float32 numbers. Order is subject (roof, kitchen, listing), then script (ascii, arabic, persian), then ID (100–999). [Encoding](encode.py) averages all token embeddings including the special tokens, normalizes the result, and repeats in reverse order. [Scoring](study.py) takes a float64 dot product for each of 43,740,000 query and listing pairs, rounded to seven places before comparison. A similarity score is not a probability.

**Ranks.** best_rank counts all scores higher than the target and adds one. worst_rank counts those higher or equal. A tie affects inclusion only if the cutoff falls between those ranks. At size ten the correct record never straddled the cutoff. Two lists tied between non-target records at positions ten and eleven. The [example return generator](reference.py) orders equal scores by ascending listing ID and refuses to decide a cutoff tie involving the correct listing. At a list size of 20, two correct records did straddle the cutoff. [Depths](results/depths.csv) separates such cases.

**Controls.** both_ascii_inside repeats the result of formatting both sides as ASCII and ranking normally. exact_id_first is 900 by construction because all numbers are present, unique and verified under this single register. Neither is an estimate for other systems.

**Origin.** The example number comes from the [earlier property exercise](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/photo-retest-v1.0.0). That link identifies the earlier method only. The private [design](Protocol.md) predates these runs. The 100 versus ten comparison was selected after inspection. The stored results were checked using a second sorting calculation by the same assistant. No independent human verification is implied.
