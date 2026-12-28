# Which result are you citing?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [فارسی](README.fa.md) · [العربية](README.ar.md) · [AI for business decisions](../README.md)

A score of 2/4 can mean two different things here. A rule got two of four listing decisions right. In a separate test, two of four delivered files matched an approved list. Which one did you check?

The citation button on the repository page describes the original eight-history checker. For a different finding, follow its title below. Use the analysis and the data references together for repeat purchases.

Eight works by Samadi plus the original retail dataset by Daqing Chen. Choose one format to import all nine references. The citation titles are in English.

[RIS](https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/main/references/works.ris) · [BibTeX](https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/main/references/works.bib) · [CSL JSON](https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/main/references/works.csl.json) · [Source files and exact revisions](evidence.csv)

<a name="handoff"></a>

## What can three messages tell you?

In eight fictional print orders, a fixed rule could match at most five final decisions using the last three messages. Adding a handoff note raised that ceiling to seven. No model was scored.

Samadi, Ahmadreza (2026). [Can the AI tell two orders apart? An offline checker for conflicting decisions](https://a-samadi.com/studies/ai-instruction-test/) (v1.0.0).

[Read the method](../METHODS.md) · [recent-note.en.jsonl](https://github.com/ahmadreza-smdi/ai-decision-check/blob/3219ed3017df19e429fa65f304f3f129dfda7a69/examples/recent-note.en.jsonl)

<a name="listing"></a>

## Two of four listing decisions

Each source ID occurs with one correct listing and one wrong listing. All four binary rules that read only the source get two of four decisions right. A wrong attachment and an unnecessary review have different consequences.

Samadi, Ahmadreza (2026). [Can a supplier pass without reading the listing?](https://github.com/ahmadreza-smdi/ai-decision-check/tree/c3fd8a7500bf087400b66fa1118642526ce7547d/property) (v1.0).

[Read the method](../property/README.md) · [property-photos.jsonl](https://github.com/ahmadreza-smdi/ai-decision-check/blob/c3fd8a7500bf087400b66fa1118642526ce7547d/property/property-photos.jsonl)

<a name="retest"></a>

## Can a third round expose a shortcut?

A rule can use row position to pick just one field to read. Of 2,024 possible sets of three different orders, 96 limit this family of rules to eight correct decisions out of twelve. The examples are fictional.

Samadi, Ahmadreza (2026). [How to retest property photo matching when a shortcut can score 8 out of 8](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/photo-retest-v1.0.0) (v1.0.0).

[Read the method](../property/order/README.md) · [triples.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/731d6092fbe51804183e6d76f2674ddc97678a90/property/order/triples.csv) · [orders.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/731d6092fbe51804183e6d76f2674ddc97678a90/property/order/orders.csv)

<a name="delivery"></a>

## Two of four delivered files

For fictional listings 304 and 403, two files matched the approved list. All four matched a list copied from the delivery itself. A reader still needs to check what the photos show.

Samadi, Ahmadreza (2026). [One property photo delivery, two results](https://github.com/ahmadreza-smdi/ai-decision-check/blob/photo-files-v1.0.0/property/files/README.md) (v1.0).

[Read the method](../property/files/README.md) · [References.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/65e5bc23a8b0b837a804ad4612f6d6e5bdc91e79/property/files/References.csv)

<a name="previews"></a>

## What a file count misses

Across 360 pages on one saved site, 59,826 of 64,620 simulated pairwise swaps changed which preview belonged to each page involved. File counts stayed the same throughout. No property photos were tested.

Samadi, Ahmadreza (2026). [A batch can have the right files in the wrong places](https://github.com/ahmadreza-smdi/ai-decision-check/blob/photo-files-v1.0.0/property/files/STUDY.md) (v1.0).

[Read the method](../property/files/STUDY.md) · [Exchange-totals.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/65e5bc23a8b0b837a804ad4612f6d6e5bdc91e79/property/files/Exchange-totals.csv) · [Page-images.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/65e5bc23a8b0b837a804ad4612f6d6e5bdc91e79/property/files/Page-images.csv)

<a name="digits"></a>

## Which digits changed the rank of listing 357?

With 900 fictional listings and a catalogue using 0–9, one text model put listing 357 first for a roof label. Changing just the query digits moved it to 762nd in Arabic (٣٥٧) and 506th in Persian (۳۵۷). The model never saw a photo.

Samadi, Ahmadreza (2026). [Does the right property reach the ID check?](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/property-search-v1.0.0) (v1.0).

[Read the method](../property/shortlist/README.md) · [case357.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/3dbddf06dd332d6aa77acbc9a36907a5eeec6379/property/shortlist/results/case357.csv)

<a name="vendors"></a>

## What do two scores of 9/12 hide?

Compare the first trial with the loading trial. Both get 9 of 12 decisions right and both miss C28. Keep the first trial and switch the second to the listing trial. The scores stay the same but the shared error moves to D75. All trials were constructed.

Samadi, Ahmadreza (2026). [Twelve decisions. An AI vendor evaluation scorecard](https://github.com/ahmadreza-smdi/ai-decision-check/tree/vendor-scorecard-v1.0.0/vendors) (v1.0.0).

[Read the method](../vendors/README.md) · [answer-key.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/f1d0ed00c41568b16d38f79e0c7f5bc837001383/vendors/answer-key.csv) · [trial-first.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/f1d0ed00c41568b16d38f79e0c7f5bc837001383/vendors/trial-first.csv) · [trial-loading.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/f1d0ed00c41568b16d38f79e0c7f5bc837001383/vendors/trial-loading.csv) · [trial-listing.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/f1d0ed00c41568b16d38f79e0c7f5bc837001383/vendors/trial-listing.csv)

<a name="retail"></a>

## 345 of 400 list places

Across four lists of 100 at one historical retailer, 345 model selections had another purchase within 28 days. Sorting by purchase days and then recency gave 343 or 344, depending on a tie. A customer could appear in more than one list. The analysis cannot attribute purchases to outreach.

Samadi, Ahmadreza (2026). [Does customer spending improve repeat purchase prediction?](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/repeat-purchase-v1.0.0) (v1.0.0).

[Read the method](../retail/README.md) · [results.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/f55c8abc721161384157f23c497d1599062ba579/retail/results.csv) · [ties.csv](https://github.com/ahmadreza-smdi/ai-decision-check/blob/f55c8abc721161384157f23c497d1599062ba579/retail/ties.csv)

Original retail data · Chen, Daqing (2015). [Online Retail](https://archive.ics.uci.edu/dataset/352/online%2Bretail). UCI Machine Learning Repository. [DOI 10.24432/C5BW33](https://doi.org/10.24432/C5BW33)

## Check one result offline

From the full repository folder, run these commands with Python 3.9 or later. The first checks the saved tables. The second exports just the retail analysis and its dataset. No external packages or network access are needed.

```sh
python3 references/verify.py
python3 references/verify.py --only retail --format ris
```

Work IDs for the command · [`handoff`](#handoff) · [`listing`](#listing) · [`retest`](#retest) · [`delivery`](#delivery) · [`previews`](#previews) · [`digits`](#digits) · [`vendors`](#vendors) · [`retail`](#retail)

AI assisted with the guide and checks. The checks read the published tables. They do not rerun the models or establish independent review.
