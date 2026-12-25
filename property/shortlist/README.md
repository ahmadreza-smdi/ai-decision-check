# Can a change of digits hide the correct property in AI search?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Business AI evaluation · 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

**Listing 357 ranked first. Written as ٣٥٧ in the search, the same property ranked 762nd.** A person checking the first ten results cannot rescue a record that never reaches them.

**How unusual was 357?** The plan named it before the run. I checked its position in the distribution afterward. Of the 554 Arabic targets originally in the top ten, only ten fell to rank 762 or worse. The median new rank for those 554 was 29.

**[Recalculate the 900 scores for each search](Samadi-Listing-357.html)** · Save the HTML file and open it locally. Choose Arabic or Persian. Set the review limit to ten. Find the first position that would let a reviewer see property 357 again. On GitHub, use **Download raw file** or the [release downloads](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/property-search-v1.0.0).

[Explore the saved results offline](Samadi-Property-Search.html) · [Run your own test](Trial.md) · [Reproduce the study](Method.md) · [Credit](CITATION.cff)

## One roof, two ways to write its number

A fictional portal has 900 listings, numbered 100 to 999. The record for an incoming roof photo has a verified property ID. A multilingual MiniLM text model ranks the listing labels. The system sends only ten to a reviewer. The model never sees the image.

The correct label in the catalogue stays **الإعلان 357**. The Arabic search text changes only in the digits.

| Incoming text | First listing | Similarity of first | Similarity of 357 | Rank of 357 |
|---|---:|---:|---:|---:|
| العقار 357 · صورة السطح | 357 | 0.6417743 | 0.6417743 | 1 |
| العقار ٣٥٧ · صورة السطح | 358 | 0.5973581 | 0.3939801 | 762 |

Write the numbers in the catalogue with Arabic-Indic digits as well and the second query finds **٣٥٧ in second place**, behind ٣٥٦. [Inspect all 54 versions of property 357](results/case357.csv).

## Which listings made the cut?

For each verified number, run the roof query twice against a catalogue with Western digits. Count the cases where the correct listing appears among ten results. The Arabic and Persian tests change to different digit sets.

| Text and digit change | In before | In after | Left the list | Entered | Stayed out |
|---|---:|---:|---:|---:|---:|
| Arabic · 357 → ٣٥٧ | 554 | 155 | **399** | 0 | 346 |
| Persian · 357 → ۳۵۷ | 612 | 133 | **480** | 1 | 287 |

In Persian, subtracting the two totals gives 479. The separate count of **480 losses and one gain** matters if you want to know which queries lost the right record.

## What if the supplier says the total recovered?

**554 before. 554 after. Which 107 properties disappeared?** In a follow-up, I kept ten results per original Arabic query and allowed more suggestions after the digits changed. It took 105 suggestions per query to reach 554 correct listings again. Only 447 of those were the same properties. Ask for the IDs behind the total.

| Arabic roof searches | Before | After | Found both times | Lost | Gained | Missed both times |
|---|---:|---:|---:|---:|---:|---:|
| Ten suggestions each | 554 | 155 | 155 | 399 | 0 | 346 |
| Ten before, 100 after | 554 | 542 | 440 | 114 | 102 | 244 |
| Ten before, 105 after | 554 | 554 | 447 | 107 | 107 | 239 |

I chose the longer lists after seeing the results. This comparison changes **both** the digit format and the review limit. It cannot isolate the effect of the digits. A larger list may require more work. Review time was never measured.

[Compare the 900 IDs in each language](results/paired_ids.csv) · [Recalculate the counts](compare_ids.py) · [Check the method](Method.md)

[All paired changes](results/from_ascii_10.csv) · [Six list sizes](results/depths.csv) · [Every ranking](results/ranks.csv)

## A test to take to a demo

1. Choose a verified property number. Ask for the candidate list **before** the final ID check.
2. Keep the catalogue and all words fixed. Change just the format of the incoming number. Record the rank both times, including an empty response.
3. Ask what happens when the right record is missing. A suggestion alone tells you nothing about whether the application attaches a photo, requests review or stops.

Here all IDs share a known issuer and a single register with no duplicates. A lookup on the verified number under the register’s digit rules finds 900 of 900 by construction. Standardizing the digits and then running text search recovers only the Western-digit baseline. Check the issuer, format rules, leading zeros, duplicates and missing IDs before applying any conversion elsewhere.

These results come from one quantized text model, fictional labels and repeated templates. They measure retrieval on this set. They do not estimate production risk, judge a supplier, test image recognition or rank languages. The [plan](Protocol.md) fixed the Arabic comparison and property 357 before this run. No independent peer review. Prepared with AI assistance.

**To cite the method** use Ahmadreza Samadi (2026), *Does the right property reach the ID check?* Study 1.0. Include the language, subject, digit formats, list size and whether the result is yours. [Bibliography](citation.bib) · [RIS](citation.ris) · [Earlier property exercise](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/photo-retest-v1.0.0) · [Font notices](OFL.txt)
