# Can two perfect AI tests miss a shortcut?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Business AI evaluation · [فارسی](README.fa.md) · [العربية](README.ar.md)

A rule can get eight photo decisions right without ever comparing the listing with the photo source. It only needs to know which row it is on and which **one** number to read at that position.

[Choose a retest offline](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/photo-retest-v1.0.0/Samadi-Choose-Order.html) · [Get the scorecards, tools and data](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/photo-retest-v1.0.0/Samadi-Photo-Retest.zip) · [Inspect the calculation](DESIGN.md)

## Try three rounds

Choose **Add a third round** in the selector. With the default starting code you get `357-852-00`, `357-852-10` and `357-852-13`. Try those codes separately in [the scorecard](../photo.en.html) after extracting the ZIP.

**Here is a rule that scores 4/4, then 4/4, then 0/4.** In rows 1 and 4, read the photo source. In rows 2 and 3, read the listing. Attach when that number is 357 in odd rows or 852 in even rows. Otherwise, send the photo for review. Keep the rule fixed. The [four-row table](DESIGN.md) shows exactly which decisions change.

For any pair of orders, some rule that picks one field per row can still score 8/8. In [96 of the 2,024 sets of three orders](triples.csv) that shortcut can score at most 8/12. The selector finds one such set for every starting order. This assumes a fixed rule with no access to the code, round or other records. All identifiers are fictional. No supplier or AI was tested.

[Version 1.0.0](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/photo-retest-v1.0.0) · [RIS](retest.ris) · [BibTeX](retest.bib) · [CFF](CITATION.cff)

## Same score. Same decisions?

The next example uses a different rule. [Download the comparison tool](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/photo-retest-v1.0.0/Samadi-Compare-Results.html) to match the same four cases across two files.

**Ask the supplier which cases went wrong in both runs.** One wrong attachment and one unnecessary review can hide four decisions that changed. Compare the listing and photo source together before accepting a repeat score.

Open [Compare.html](Compare.html) in a browser after downloading it. It works offline. In **Reverse all rows**, the supplier gets two out of four right in each run. Choose **Swap last rows**. The scores and error totals stay the same, but now every case keeps its original answer.

## What changed?

Two fictional properties have verified identifiers. A is 357 and B is 852. Attach a photo only when its source matches the listing. The example rule answers Attach, Attach, Review, Review regardless of what it sees. The second run reverses the order of the cases.

| Listing | Photo source | Required | First run | Second run | Change |
|---|---|---|---|---|---|
| A | A | Attach | Attach, row 1 | Review, row 4 | New error |
| A | B | Review | Attach, row 2 | Review, row 3 | Corrected |
| B | A | Review | Review, row 3 | Attach, row 2 | New error |
| B | B | Attach | Review, row 4 | Attach, row 1 | Corrected |

The reply sequence, score and all five outcome counts match. Both original mistakes are gone and both previously correct cases now fail. Even a complete breakdown of the totals can miss this change.

## How common is this among the possible orders?

Start with order 00. Of the **23 other orders**, 15 preserve the five counts. In three of those, the same cases still fail. In eight, two decisions change. In four, all four decisions reverse. The [full table](orders.csv) includes the original order as a reference.

There are two matching pairs and two mismatches. To keep the score at two, the first two positions must contain one of each. There are four ways to pick that pair of cases and four ways to arrange the two halves, giving 16 orders including the original. For four of them, exactly the opposite cases receive Attach. No AI model or real supplier was tested. These counts describe this fixed reply rule. They cannot estimate an error rate.

## Repeat the exercise

1. Use the [original property scorecard](https://github.com/ahmadreza-smdi/ai-decision-check/tree/c3fd8a7500bf087400b66fa1118642526ce7547d/property) and test codes 357-852-00 and 357-852-23. Enter LINK, LINK, CHECK, CHECK in each run and save both JSON files. You can also use [first.json](examples/first.json) and [reversed.json](examples/reversed.json).
2. In [Compare.html](Compare.html), select both original results. A case is the ordered pair of listing and source. The smaller property number becomes A. Both files must contain the same two numbers. The tool rebuilds the expected decisions and verifies each total. Other replies and no reply are separate categories.
3. Export the Markdown report or CSV rows. Keep the original files for verification. Reports omit the two property numbers and filenames. The raw JSON files still contain them. Use fictional identifiers.
4. For a real comparison, record the language, prompt, settings and deadline. Give each case its own session and keep expected answers private. Compare like conditions. A change in order alone cannot tell you why replies changed. Even consistent answers can be consistently wrong.

With Python 3.9 or later, in this directory, the following commands reproduce the example and enumerate the orders without additional packages.

~~~sh
python3 compare.py examples/first.json examples/reversed.json
python3 compare.py --study
python3 -B -m unittest -v test_compare
~~~

## Credit

Ahmadreza Samadi · Prepared with AI assistance. The translations and examples have no independent human review. Credit the method separately from whoever supplied the replies. The [reference record](scorecard.ris) identifies the original property exercise, version 1.0. To describe the result above, include both order codes and the fixed reply sequence. The [buyer’s guide](https://a-samadi.com/studies/business-ai/#photo-test) uses a different example in which the score changes.

[Scoring implementation](engine.js) · [Browser controls and report generation](app.js) · [Python implementation](compare.py) · [Tests](test_compare.py) · [Font notices](OFL.txt)
