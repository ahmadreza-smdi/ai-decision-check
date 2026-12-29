# A backup fixed all seven reported failures. Why did 25 files still fall short?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

**A document AI fallback can catch a failed run and still miss a bad extraction.** In a replay on 72 DocuBench files, Gemini 3.5 Flash reached 95% on 40. Replacing only the seven runs marked `failed` with the stored DocuPipe high outputs raised that to **47 of 72**. The rule kept 25 results below 95% because those runs reported `ok`.

[Download the offline fallback test](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/document-fallback-v1.0.0/Samadi-Document-Fallback.html) · [Download the study and Python code](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/document-fallback-v1.0.0/Samadi-Document-Fallback-1.0.zip) · [How to reproduce it](METHOD.md) · [Original scores](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/summary.csv)

## What happened on the other 25?

| On the same 72 documents at a 95% minimum | Files |
|---|---:|
| Already passed with Gemini | 40 |
| Reported failure, switched and passed | 7 |
| Reported ok, stayed below, backup would pass | 17 |
| Reported ok, neither result reached 95% | 8 |

Look at two rows in the [decision log](decisions.csv). The [first run](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/gemini/2Kqu7k2B.json) for `2Kqu7k2B` reported failure. The [backup](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/docupipe_high/2Kqu7k2B.json) scored 99.18%. On `3VX7OcKR` the [first run](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/gemini/3VX7OcKR.json) reported ok and scored 7.30%. The [backup](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/docupipe_high/3VX7OcKR.json) scored 99.86%. The rule never selected it.

**Would the backup alone be better?** Using DocuPipe high on every file would yield 62 passes. A chooser that already knew the grades could pick a passing output on 64 files. That ceiling includes two files only Gemini passed. A live system would need a way to identify those files before seeing the grades.

## What changes with the minimum score?

<!-- replay:start -->
| Minimum | First | After switching | Backup alone | Ceiling |
|---:|---:|---:|---:|---:|
| 90% | 46 | 53 | 65 | 67 |
| 95% | 40 | 47 | 62 | 64 |
| 99% | 34 | 38 | 40 | 48 |
| 100% | 32 | 32 | 31 | 38 |
<!-- replay:end -->

The rule switches on the same seven files in each row. At full credit, none of those seven replacements passes. Six *other* files could gain full credit with the backup. Across the two other direct baselines, Claude Sonnet 5 and GPT-5.5, all 144 runs reported ok. Nine GPT outputs scored zero. The failure trigger never fired for either baseline.

## Test your own fallback

1. Decide what would trigger a switch before examining correct answers. For an invoice, a missing total might trigger review while a plausible wrong total slips through.
2. On the same files, collect both outputs and grade them independently, including cases that never triggered a switch. Use anonymous IDs. Keep customer documents out of the reader.
3. Open the downloaded HTML locally. Choose **Test my scores** and load the [fictional example](example.csv). One switch gains a pass and another loses one. The total stays at three out of six.
4. Paste your four columns. Filter the files that lost a pass or missed a better result. Check critical fields separately. The saved CSV includes the visible rows only.

[All 108 comparisons](comparisons.csv) · [216 run statuses](statuses.csv) · [Paired scores](docubench.csv) · [Why the average cannot tell you the pass rate](https://a-samadi.com/studies/ai-document-accuracy/) · [Earlier score comparison](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/document-scores-v1.0.0)

## Scope and credit

I replayed a rule using published results. I ran no models and measured no live retries, cost or latency. The 95% minimum is illustrative. I chose the pair after examining earlier results. DocuPipe publishes the benchmark and participates. The 72 files were chosen for difficulty. They cannot establish production performance or automatic approval.

Analysis by Ahmadreza Samadi with AI assistance, without independent review. Scores and status fields from [DocuBench v0.2.0](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/README.md) by Uri Merhav and Nitai Dean under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I extracted statuses, calculated the replay and added fictional rows. Credit the source data separately.

[Cite the replay (RIS)](citation.ris) · [BibTeX](citation.bib) · [Versioned release](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/document-fallback-v1.0.0)
