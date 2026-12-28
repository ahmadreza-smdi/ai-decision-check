# A batch can have the right files in the wrong places

Ahmadreza Samadi · Reproducible example 1.0 · 28 December 2026

**One test for a property AI supplier.** Keep both listing numbers, filenames and file counts. Exchange only the contents of two unit-specific files and leave the approved common lobby image alone. Have the supplier show which assignment changed. Counts and a complete list of distinct files cannot answer that question.

The [fictional examples](Fictional-cases.csv) demonstrate the rule with text stand-ins. The [checker](index.html) also reads real files locally. The following separate test uses saved website previews. No estate agency records, photographs of customers or model outputs were collected.

## A fully specified experiment

The saved site revision [14f1c892eb](https://github.com/ahmadreza-smdi/ahmadreza-smdi.github.io/tree/14f1c892eb2918e17e4c7e6f0379d36dd80ddc24) at a-samadi.com had 360 entries in its sitemap. Every page supplied one Open Graph preview image backed by a file in that same revision. All were included. The [register](Page-images.csv) records the page, language, image URL, byte length and SHA-256 fingerprint. No image files are distributed with this study.

Each page stands in for a folder ID. Its saved preview is the approved file by definition. Exchange the **file copies** between each unordered pair of pages in turn. Hold the destination names fixed and restore the originals between exchanges. This operates on copies per page. Replacing a shared asset on a server could affect many pages at once and is outside this test.

- There are 360 × 359 ÷ 2 = 64,620 exchanges. Each leaves every folder with one file. Each also preserves the collection of exact file contents, including repeated copies.
- There were 124 distinct contents. Only 54 pages used a file unique to one page. Of the 4,794 pairs with identical files, 4,560 came from one portrait on 96 pages. This deliberate reuse dominates the result. A repeated file need not be an error.
- The other 59,826 exchanges changed both destinations. The ID and content comparison detected every one. This follows directly from how the test defines change. It establishes consistency on this snapshot, with no estimate of real mistakes or detection rates in the market.

| Page pair | Same file bytes | Different bytes |
|---|---:|---:|
| Same path after removing an initial /fa/ or /ar/ | 251 | 47 |
| Different remaining paths | 4,543 | 59,779 |
| Total | 4,794 | 59,826 |

Matching normalized paths is a URL grouping rule. It cannot certify translations. On the same snapshot the 360 preview titles were distinct after Unicode compatibility normalization, case folding and collapsing whitespace. A title alone can change between editions. When crediting a page, retain the title, author and source address together.

## What changes when nine pages stop sharing a portrait?

On 26 December, three studies in three languages used the same portrait as another 87 pages. The [28 December edition](https://github.com/ahmadreza-smdi/ahmadreza-smdi.github.io/tree/8f9bda19642fb60528e841876f60ad8b6d99c90a) gave these nine pages distinct charts. The other 351 pages kept their files. For example, swapping the English [real estate](https://a-samadi.com/studies/ai-real-estate-eu/) and [construction](https://a-samadi.com/studies/ai-construction-eu/) previews originally returned the same portrait. The same swap now puts a construction chart beside a real estate finding.

| Same 360 page addresses | Distinct files | Pairs with identical files | Pairs with different files |
| --- | ---: | ---: | ---: |
| 26 December | 124 | 4,794 | 59,826 |
| 28 December | 133 | 3,975 | 60,645 |

**819 more swaps would change both destinations.** Each new chart can trade places with 87 remaining copies of the portrait. That gives 9 × 87 = 783 pairs. The nine charts also form 36 pairs with each other. The total is 783 + 36 = 819. We still compare 64,620 pairs in each edition.

The comparison rule stayed fixed. The files became easier to tell apart. A property team can use a shared lobby image deliberately. If two listings carry the same wrong lobby image, a byte comparison alone cannot establish the mistake. Ask who approved the original assignment. This exercise measures neither search results nor real delivery errors.

Run `python3 -B compare_previews.py` from this folder. It reads [the original 360 rows](Page-images.csv), replaces just [these nine rows](Nine-charts.csv) by ID and checks every pair against an independent count of repeated files. Both sources identify saved website editions. No connection is needed.

## What this cannot prove

A broken reference can agree perfectly with a broken delivery. An encoded image with a new metadata tag may look identical while its bytes differ. A single missing file and one unexpected file may be one replacement. This tool cannot determine which image is truthful or which owner approved a reuse. Independently validate the reference, inspect the flagged files and record the reason for any accepted edit. No AI model was run.

## Reproduction and citation

Run `python3 -B recount.py` from the extracted kit. It repeats every exchange from the recorded fingerprints using the checker and compares the totals with an independent count of all pairs within each group. The [result table](Exchange-totals.csv) preserves the four groups. This package can reproduce the comparison from the saved evidence. Rechecking the original bytes requires the identified revision. URLs in the register describe that snapshot and may change.

Samadi, Ahmadreza (2026). *A batch can have the right files in the wrong places*. Offline comparison, code and saved preview assignments, version 1.0, [repository and files](https://github.com/ahmadreza-smdi/ai-decision-check/tree/photo-files-v1.0.0/property/files). [RIS](file-check.ris) · [BibTeX](file-check.bib)

AI assisted with the method, code, analysis, writing and translation. No independent review has been completed.
