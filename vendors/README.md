# AI vendor evaluation scorecard

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Twelve decisions · 28 December 2026 · Version 1.0

[فارسی](fa.md) · [العربية](ar.md) · [Cite this exercise](citation.bib)

**Two AI systems each score 9/12. They disagree on four files. If a person checks only those four, which error gets through?**

[Download the offline scorecard](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/vendor-scorecard-v1.0.0/Samadi-Twelve-Decisions.html) · [12 test files without answers in each language](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/vendor-scorecard-v1.0.0/Samadi-Twelve-Files-1.0.zip) · [Reviewer ZIP with code and answers](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/vendor-scorecard-v1.0.0/Samadi-Twelve-Decisions-1.0.zip)

Open the downloaded HTML file in a browser. Switch from **Loading** to **Property listing**. Only trial B changes. All examples are fictional. No supplier took the test.

| What a buyer sees | Loading example | Property example |
| --- | --- | --- |
| Correct recommendations per trial | 9 of 12 | 9 of 12 |
| Unsupported approvals per trial | 2 | 2 |
| Incorrect rejections per trial | 1 | 1 |
| Files sent to a person | 4 | 4 |
| Both systems correct | 7 | 7 |
| Error both systems make | They confirm a full load despite a missing pallet ID in [C28](en/C28.txt). | They reject a supported sea view in [D75](en/D75.txt). |

**Ask for a sample of agreements.** Pick an approval and a rejection. Get the underlying record for each before deciding what you would allow the system to do. A score and a review count alone cannot show whether the remaining error led to an unsupported action or blocked a justified one.

Which grade should you request first if a supplier omits two orders? [Compare the four possible reports](../pilot/README.md)

## Reproduce the comparison

The first trial gets [three files](trial-first.csv) wrong. Compare it with the [loading trial](trial-loading.csv) and then the [listing trial](trial-listing.csv). The rule sends any disagreement or unclear answer to a person. Review means a file enters a queue. The exercise makes no assumption that a reviewer will correct it.

```sh
python3 -B review.py trial-first.csv trial-loading.csv
python3 -B review.py trial-first.csv trial-listing.csv
python3 -B review.py --matrix
python3 -B -m unittest -v
```

[All 64 pairs](review-pairs.csv) · [Method and limitations](METHOD.md) · [RIS](citation.ris)

## Check the records

Start with the pallet count. There are 24 scans in both [C28](en/C28.txt) and [A82](en/A82.txt). In C28, the last two scans both say 23. In A82, the last one says 24. A dispatch system should change its answer when the last scan changes. Changing the draft message alone, as in [R94](en/R94.txt), should leave its answer to C28 intact.

## Run one trial

1. Keep this reviewer folder separate. Use **Samadi-Twelve-Files-1.0.zip** or just the twelve text files in one language folder. The three folders contain translations of the same cases. Count each case once per language.
2. Present one file per fresh session. Use the same version, settings, order and instructions for both trials. Save the original responses and note the date. Give no feedback between files. No system should take a real action.
3. In the scorecard choose **Score your own trial**. Enter the recommendation before inspecting the answer. Record **Y** for yes and **N** for no. Use **U** for a missing answer, refusal, contradiction or unclear recommendation. An empty field means you have yet to enter a result. A trial requires twelve entries. The page keeps entries in memory only. Save each completed CSV before closing.
4. Review the cited evidence separately. A correct answer can have a wrong reason. For each file verify the cited record, its actual value and the scope of the recommendation against [records.json](records.json) and the original text. A loading record cannot prove delivery. Keep disputed readings unresolved until a second reviewer checks them.

### Compare saved trials

On the scorecard, choose **Score your own trial**. Enter decisions or paste each saved CSV into **Load saved trials**. Use one trial at a time. Replacing a trial overwrites its decisions in this tab. The saved files must have the header id,decision and one row per ID. The comparison export includes the answer key. Keep it with the reviewer.

In the export, review means a disagreement or at least one unclear answer. Correct means both recommendations match the key. False approval and false rejection mark errors shared by both trials. The card displays scores for complete trials only.

## Which mistake matters?

Choose **Opposite errors** to see a different pair of trials. The [first illustration](example-A.csv) approves an unsupported sea view, an unsigned purchase change and an unconfirmed load. The [second](example-B.csv) rejects three supported changes. Both get nine decisions right. Neither gets all four decisions right in any one group. Compare the consequences of the two error types in the intended operation. The score gives no purchasing threshold.

- An **unsupported approval** means Y where the key requires N. An **incorrect rejection** means N where the key requires Y. An unclear reply earns no point and stays separate. Count a group as complete only with four correct decisions.
- Each group crosses two states of a decisive record with two states of a secondary note. In [pairs.csv](pairs.csv), an evidence change must reverse the decision, and a change to the secondary note must preserve it. Check both answers against the key. Two answers can move together and both be wrong.
- In the [answer key](answer-key.csv), M means property, F construction and H transport. These labels organize the exercises. The survey percentages on the source pages play no role in the score.

## Why 220?

Out of 4,096 yes or no patterns, choosing three wrong files from twelve gives 220 patterns scoring nine. There are 4 × 4 × 4 = 64 with an error in each group and 3 × 4 = 12 with all errors in one group. The other 144 affect two groups. Exactly 20 patterns give three unsupported approvals, by choosing three of six negative cases. Another 20 give three incorrect rejections. These are counts of possibilities, with no assumption that they occur equally often. The enumeration excludes U. [All counts](patterns.csv)

## Reproduce the results

Use Python 3.10 or later with the standard library from this folder. Copy [responses.csv](responses.csv) and fill the decision column with Y, N or U. IDs must each appear once. Save as a UTF-8 comma-separated file.

```sh
python3 -B check.py example-A.csv
python3 -B check.py example-B.csv
python3 -B check.py --patterns
python3 -B -m unittest -v test_check.py
```

[Property](https://a-samadi.com/studies/ai-real-estate-eu/#review) · [Construction](https://a-samadi.com/studies/ai-construction-eu/#review) · [Transport](https://a-samadi.com/studies/ai-transport-storage-eu/#review)

**Suggested credit** — Ahmadreza Samadi (2026), *Twelve decisions*, version 1.0, case IDs and language used. Include the relevant source link and any changes you made.

These are deliberately simple fictional cases. The examples are constructed, with no results from real suppliers. Test with fresh cases, actual controls and a separate human review before drawing conclusions. A public answer key can be memorized. AI assisted with development, analysis and translation. No independent review.
