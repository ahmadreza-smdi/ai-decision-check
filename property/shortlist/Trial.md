# Check a search system before the final ID check

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 2026 · Study 1.0 · [Results](README.md) · [Reproduction](Method.md)

**Question for the operator.** If all the words and the intended property stay the same, does the right listing still reach the person who checks the ID?

## Try the supplied result

Extract the folder and run from this directory using Python 3.10 or later. The generator and scorer use only the standard library. Pick a directory name that does not already exist.

~~~sh
python3 -B trial.py new demo
python3 -B trial.py score demo example.csv
~~~

The [reference return](example.csv) uses the default Arabic roof example, an ASCII catalogue, Arabic-Indic variation and seed 357. Expect [this result](example.json) with 554 and 155 correct listings inside the respective top tens. The reference is a replay of this study. Acknowledging a file or reusing it does not establish an independent trial.

## Run a new comparison

1. Choose a subject, language and catalogue format. Pick a fresh seed. State the retrieval system, date, version, index settings, timeout rule and any preprocessing before the run. Use one configuration throughout. Decide whether the verified ID is allowed as an exact lookup or only as part of the text. Label those results separately.
2. Generate a new folder. The example below tests Persian text, a kitchen photo, Western digits in the catalogue and a change to Persian query digits. Available text languages are en, fa and ar, subjects roof or kitchen, catalogue digits ascii, arabic or persian, and query variants arabic or persian. The control always uses ascii queries.
3. Keep the original files. Index the 900 text fields in `listings.csv`. Each listing has a record code beginning with L. Search once for each of the 1,800 texts in `queries.csv`. The Q codes identify requests. Exclude L and Q codes from matching. Keep the first response per request. These codes identify rows within a configuration. They do not hide the protocol or protect against deliberate fitting.
4. Complete a **copy** of `return.csv` with one row per request. Use `LIST` and exactly ten different record codes in rank order. For zero results use `EMPTY` with blank slots. For a timed-out request use `TIMEOUT` with blank slots. A partial list is outside this fixed-ten protocol. Record it separately and report the trial as incompatible. Never invent or pad missing rows. Return UTF-8 CSV with the original header, under one megabyte.
5. Run the scorer on the completed copy. Unknown, missing, repeated and incompatible rows stop scoring. Keep the exact files used for your comparison.

~~~sh
python3 -B trial.py new search_test --language fa --subject kitchen --catalogue ascii --variant persian --seed 8207
python3 -B trial.py score search_test my_return.csv
~~~

## Report what happened

Use counts out of all 900 requests in each format. Empty results and timeouts both count as missing the target. Read their separate counts before attributing a change to ranking. The paired table compares the two returns for the same property. Record which targets entered and left. State whether search provided suggestions only, or whether any decision was tested afterward. An omitted listing is a retrieval failure in this test. It does not prove a photo was attached incorrectly.

A short reporting form follows. Fill it only after doing the work.

> We used Ahmadreza Samadi’s *Does the right property reach the ID check?* (Study 1.0, 2026). Our search method was ____. The text language and subject were ____. Catalogue digits used ____. Query digits changed from ASCII to ____. Our returns included the target in ____ and ____ of 900 cases. ____ dropped out and ____ entered. We recorded ____ empty results and ____ timeouts. We evaluated ____.

Results belong to the evaluator. No affiliation, independent validation or endorsement is implied. Do not include personal or customer records in this fictional test.
