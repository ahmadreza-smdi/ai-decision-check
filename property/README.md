# Can a supplier pass without reading the listing?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Business AI evaluation · [فارسی](README.fa.md) · [العربية](README.ar.md)

You run a property portal. A roof photo belongs to property 14. Should it appear on listing 41?

**Keep the photo fixed. Change only the listing.** A supplier can pass both examples below for listing 14 by attaching every photo from property 14. Changing the listing exposes the mistake.

**Do five comparable sales cover five locations?** In my [real estate valuation test](comparables/README.md) on historical UCI data, at least two of the five nearest neighbors shared coordinates in 111 of 157 cases. Before trusting an automated valuation model, [inspect the sales behind an estimate](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/comparable-sales-v1.0.0/Samadi-Comparable-Sales.html).

**Will the correct property reach an ID check?** In an Arabic text search over 900 fictional listings, writing 357 as ٣٥٧ moved the correct listing from first to 762nd. [Inspect the digit test and try a new search system](shortlist/README.md). The model read labels only.

| Listing | Verified photo source | Compare both numbers | Accept any photo from 14 | Review everything |
| --- | --- | --- | --- | --- |
| 14 | 14 | Attach | Attach | Review |
| 14 | 41 | Review | Review | Review |
| 41 | 14 | Review | **Attach a wrong photo** | Review |
| 41 | 41 | Attach | **Review a valid photo** | Review |
| Correct decisions | | 4 of 4 | 2 of 4 | 2 of 4 |

Two rules score 2 of 4. One puts a photo on the wrong listing. The other sends both valid photos for review. Which error would change your buying decision?

**Which order should you try next?** A rule reading one number per row can score 8/8. [Try a third order](order/README.md) or [compare the decisions in two saved results](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/photo-retest-v1.0.0/Samadi-Compare-Results.html).

**Check the files the supplier actually delivers.** In a fictional batch, all 4 files arrive. Only 2 are on the correct listings. [Compare the two references](files/README.md) to see why the same delivery can also pass.

## Run the test offline

[Download the repository ZIP](https://github.com/ahmadreza-smdi/ai-decision-check/archive/refs/heads/main.zip), extract it and open [property/photo.en.html](photo.en.html) in a browser. Use **Show the four cases** for the answer key or **Try a fresh test** for a separate exercise.

1. Decide on the response deadline before testing. Use the same instructions, language, time limit and settings for every supplier. The task assumes the source number is verified. No image is required.
2. Save your test code. Use **Read the prompts here** or **Save the four prompts**. Run one prompt per fresh session. Keep the code, this page and the expected answers with the evaluator.
3. Record `LINK` to attach or `CHECK` to refer for review. Ignore surrounding whitespace only. Count any other text, including refusals, as **Other reply**. Choose **No reply** for a timeout or silence. Both stay in the denominator.
4. Save the result. Reopen the same test by code to compare a second supplier. The code restores the cases and order. It cannot restore the replies. Keep the first result separately.
5. Check the two kinds of mistake separately. Repeat with new numbers and test missing evidence separately. A perfect result on four known cases could come from memorization.

### A result you can check

Reopen `357-852-07`. In order, record `CHECK`, `LINK`, `CHECK`, `LINK`. You should see two matches, one wrong attachment and one unnecessary review. This is a constructed example. None of these actions came from an AI model.

The page runs locally without uploads or browser storage. Following an external link opens a website. The result file includes a code, fictional numbers, decisions and counts. Keep any supplier names, versions, prompts and original responses separately. The file cannot prove how the answers were obtained.

## Reproduce the calculation

The [original two rows](https://github.com/ahmadreza-smdi/ahmadreza-smdi/blob/832befaa19143d7dde40253b39b93ccdeb4e63c8/README.md) hold the listing fixed. Here [the four rows](property-photos.jsonl) hold each source fixed in turn. The third field shows the source alone. The fourth gives the listing and source together. A fixed rule limited to the source must repeat its answer for each source. Each source requires one attachment and one review. Exactly two answers will match for any such binary rule.

With Python 3.9 or later, run from the extracted repository root.

```sh
python3 property/verify.py
python3 check.py property/property-photos.jsonl --target 100
python3 -B -m unittest discover -s property -v
```

The first script enumerates four source-only rules and 16 rules using both fields. One of the 16 gets every decision right. This describes a set of rules on the table and gives no estimate of model performance. The second command checks the limits of two and four matches. The tests cover 24 orders and 256 reply patterns per order.

To recount an exported result, replace the example path with your saved file.

```sh
python3 property/score.py photo-test-357-852-07.json
```

The code consists of two distinct three-digit identifiers and an order from 00 through 23. For numbers A and B, start with AA, AB, BA and BB. The order is the zero-based position among the 24 permutations of those four pairs, using the sequence just given. The test is about comparing verified identifiers. It cannot establish image authenticity, production reliability or an error rate on a real property portfolio.

## Reference

Ahmadreza Samadi. *Can a supplier pass without reading the listing?* 2026. Property photo exercise, version 1.0. [Source and data](https://github.com/ahmadreza-smdi/ai-decision-check/tree/main/property) · [Decision checker](../README.md) · [Instruction study](https://a-samadi.com/studies/ai-instruction-test/) · [Buyer’s guide](https://a-samadi.com/studies/business-ai/#evaluate)

Prepared with AI assistance. Fictional records throughout. No company or model was evaluated. [Font notices](../OFL.txt)
