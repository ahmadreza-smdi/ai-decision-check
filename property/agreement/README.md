# When four AI searches agree on the wrong property listing

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 30 December 2026 · AI-assisted analysis · No independent review

[فارسی](README.fa.md) · [العربية](README.ar.md)

Put property files **507, 508 and 509** on a desk. Search for each one using its roof, kitchen, balcony and bathroom labels. In this experiment, every search puts **listing 507** first. Only the first file belongs there.

I would hold all three files if each listing should receive exactly one. Taking the first file on trust makes the outcome depend on arrival order. If a valid, unique source ID is already available, look it up directly. This experiment deliberately tests what goes wrong when text search gets to choose instead.

[Try the offline reader](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/listing-agreement-v1.0.0/Samadi-Agreement.html) · [Get the data, code and saved vectors](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/listing-agreement-v1.0.0/Samadi-Listing-Agreement-1.0.zip)

In the reader choose **All four labels**, enter **508**, then change the batch size from one file to 900. With one file the mistake passes. In the full batch, three different files compete for the same listing. Switch the search language to Persian and enter **440**. All four searches pick 460 and no other agreed file claims it. The error survives.

## What should a supplier show?

Ask for the wrong matches among files the system would accept **and** the number left for people. Start with one text model, 900 fictional property IDs per language and one unique listing for each ID. The system needs an unambiguous first choice for every label and the same winner across labels.

| Language | Labels | Accepted | Correct | Wrong | For review |
| --- | --- | --- | --- | --- | --- |
| English | 2 | 24 | 17 | 7 | 876 |
| English | 4 | 12 | 10 | 2 | 888 |
| Persian | 2 | 130 | 61 | 69 | 770 |
| Persian | 4 | 60 | 34 | 26 | 840 |
| Arabic | 2 | 131 | 102 | 29 | 769 |
| Arabic | 4 | 93 | 82 | 11 | 807 |

The balcony and bathroom pair was the primary follow-up. The four-label rule also uses the earlier roof and kitchen searches. In English, adding these two checks cut wrong matches from seven to two but left 12 more files to review. These rules use the same cases.

## What changes when files are checked together?

Close the batch first. Among files where all four searches agree, hold every file that shares its proposed listing with another file in that batch. No answer key is used to make this decision.

| Language | Files per batch | Extra checks | Wrong held | Correct held | Accepted | Wrong among accepted | For review |
| --- | --- | --- | --- | --- | --- | --- | --- |
| English | 900 | 3 | 2 | 1 | 9 | 0 | 891 |
| English | 100 | 3 | 2 | 1 | 9 | 0 | 891 |
| English | 1 | 0 | 0 | 0 | 12 | 2 | 888 |
| Persian | 900 | 27 | 24 | 3 | 33 | 2 | 867 |
| Persian | 100 | 25 | 23 | 2 | 35 | 3 | 865 |
| Persian | 1 | 0 | 0 | 0 | 60 | 26 | 840 |
| Arabic | 900 | 15 | 11 | 4 | 78 | 0 | 822 |
| Arabic | 100 | 15 | 11 | 4 | 78 | 0 | 822 |
| Arabic | 1 | 0 | 0 | 0 | 93 | 11 | 807 |

In English the extra check held one right match and two wrong ones. Only nine files were left for automatic filing. Observing no errors in nine files gives little assurance about other records. A hold is a request for review. We did not test how a reviewer would resolve it.

For a concrete boundary case, use Persian file **630**. It points to 525. In groups of 100, files 525 and 630 are in different groups, so this check misses the conflict. With all 900 together it holds both. The [27 comparisons](batches.csv) include two other label pairs. The [file list](flagged.csv) identifies every extra review, including the correct matches.

**Use only for one-to-one assignments.** Several legitimate files for one listing would invalidate this rule. Even unique suggestions can be swapped. Model, number patterns and file order all matter. This is a text experiment with no image input, human performance measurement or live business records. Do not rank languages by these examples. I chose the extra batch check after seeing the earlier mistakes.

[How to reproduce and cite this study](Method.md) · [Earlier property ID study](https://a-samadi.com/studies/ai-property-id-search/)
