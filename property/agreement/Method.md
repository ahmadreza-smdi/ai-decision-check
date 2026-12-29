# How to reproduce the listing agreement experiment

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [English](README.md) · [فارسی](README.fa.md) · [العربية](README.ar.md)

## Read the evidence

1. Select a language and a property ID between 100 and 999 in [the offline reader](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/listing-agreement-v1.0.0/Samadi-Agreement.html). An ID identifies one file containing a set of labels. It does not represent four unrelated owners. The model saw text alone, including the number in Western digits.
2. Filter [rankings.csv](rankings.csv) on language and source. Each label has one row. An interval is the best and worst possible rank of the correct listing when scores tie. No first place was tied here.
3. Filter [decisions.csv](decisions.csv) by language, source and rule. Requiring agreement withholds every file with a tie for first place or different top choices. [agreement.csv](agreement.csv) summarizes 21 rules and language combinations. Each has 900 cases. The error percentage among accepted files has a smaller denominator than total coverage.
4. For a one-to-one assignment, decide on a complete batch before accepting files. Group only agreed files by the destination they propose. When more than one file proposes a destination, flag the whole group. Compare source and destination for scoring only after this step. [batches.csv](batches.csv) records three rules at three batch sizes in three languages. [flagged.csv](flagged.csv) has one row per additional review per scenario. The repeated group count refers to pairs of batch and destination. The source order is 100 to 999, so the first group of 100 covers 100 to 199. The single-file comparison leaves the agreement result unchanged.

The measurements overlap. Do not add rows together as separate trials. The 900 IDs, fixed strings and one model are a deliberately narrow test. When a reliable unique key is available, a direct lookup succeeds by construction here. The test does not measure customer error rates, actual human decisions or language quality.

## Which results were already known?

I reviewed the roof and kitchen rankings from the [first release](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/property-search-v1.0.0) before writing the [local comparison plan](Protocol.md) on 26 December. The balcony and bathroom pair is the primary follow-up. The four-label comparison includes the two earlier searches. I wrote the [batch plan](Batch-plan.md) on 30 December after seeing the shared failures. This extension is exploratory. Neither plan has an independent registration. AI tools assisted with this analysis and code. No independent review has been performed.

## Rebuild the tables

Download and extract [the complete archive](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/listing-agreement-v1.0.0/Samadi-Listing-Agreement-1.0.zip) and run these commands inside the folder. The first six commands need Python 3.10 or later and the standard library. The final command also needs NumPy.

```sh
python3 decisions.py
python3 batch.py
python3 build_reader.py
python3 test_agreement.py
python3 test_batch.py
python3 read_case.py fa 630
python3 score.py
```

The checks read the supplied files. The explicit write option on each builder replaces its own outputs. The two test files verify the decisions and recompute batch results from raw rankings. To use the grouping function with other data, supply one batch at a time as pairs of unique file keys and proposed listing keys. Use strings. Leave unresolved proposals as None. No expected result is required.

```python
from batch import repeated_destinations
files = [('case-a', '507'), ('case-b', '507'), ('case-c', None)]
assert repeated_destinations(files) == {'507': ['case-a', 'case-b']}
```

[score.py](score.py) uses archived normalized float32 vectors, float64 products and scores rounded to seven decimals. It reproduces 5,400 old Western-digit results against [the original rankings](source/ranks.csv) before evaluating the two new labels. The 10,800 new and repeated rankings are saved together. Each label ranks all 900 listings in the same language.

For a fresh encoding, use local copies of the files identified in [inputs.json](inputs.json) and the packages and architecture listed in [source/runtime.json](source/runtime.json). The model is the quantized ARM64 version of sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2. [pairs.py](pairs.py) defines all 13,500 inputs including the catalogues. The encoder reads the strings in both orders and checks that vectors are identical. The distribution contains no model weights. Other platforms may produce different results.

```sh
python3 encode.py /path/to/local/model fresh
python3 score.py --vectors fresh
```

## Citation

Samadi, Ahmadreza (2026). *When four AI searches agree on the wrong property listing*. Version 1.0.0. [Source and downloads](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/listing-agreement-v1.0.0). Cite the file, language, rule, batch size and both denominators. For instance, for Persian text under all_four with batch_size 900, two of 33 retained matches were wrong, and 867 of 900 files went to review.

[Citation metadata](CITATION.cff) · [BibTeX](citation.bib)
