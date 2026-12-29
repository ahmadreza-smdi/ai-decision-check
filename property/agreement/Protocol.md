# When two AI searches agree, is the listing right?

Ahmadreza Samadi · 26 December 2026 · Local analysis plan

## What we have already seen

The first exercise is exploratory. The earlier property study contains ranks for roof and kitchen labels. In the English text with Western digits in both requests and catalogue, the top suggestions matched each other for 55 of 900 IDs. Only 28 of those matched the requested ID. All 27 language and digit combinations for those two subjects have already been inspected. This motivated the new comparison. The protocol is a local record, without independent registration.

## What we will compute next

The new labels are balcony and bathroom. Keep the 900 fictional IDs from 100 through 999, the catalogue labels, the quantized multilingual MiniLM model, the punctuation, the numeric format and the ranking rule. For this follow-up use Western digits in both catalogue and query, separately in English, Persian and Arabic. The exact strings are in [pairs.py](pairs.py). Every number exists once per catalogue. The search receives a text label only. It sees neither a photo nor a second search.

**Primary question.** When both new searches give the same unambiguous first choice, how many of these choices are wrong? Report separately for all three languages with the number accepted, correct, wrong, disagreed and tied, out of 900 each. Report accepted coverage and wrong among accepted with their explicit denominators. If no pair agrees, leave the conditional rate undefined. A single shared error disproves the claim that agreement guarantees identity in this setup. No shared error would leave its general safety unproven.

**Secondary questions.** Compare taking the first label alone, taking the second alone, accepting only agreement and requiring all four labels to agree. Calculate the same counts for the original pair. For each pair, retain which IDs the rule declines to accept compared with using the first suggestion alone. Report the first wrong agreement in ascending ID order in each group if there is one. Also show the number of distinct wrong destinations. Do not select or exclude rows after seeing the results.

Use the published encoding procedure. Normalize mean token vectors to unit length, store float32 values, score in float64, round scores to seven decimals. Accept only if every required query has a unique top match and those matches are the same. A tie takes precedence over disagreement. Compare the destination ID with the known source ID only after deciding. Count one decision per ID, language and rule. Do not add these overlapping groups as independent observations. A direct lookup on the unique trusted key succeeds by construction. A repeated suggestion and a direct lookup answer different questions.

Recreate the old Western-digit results from the same model before interpreting the new ones. Stop if that reproduction fails. Encode each label again in reverse order. Retain the recipe, data, result counts, tests and a record of the model inputs. Do not include any model weights. No new source of business records is involved.

## Scope

All examples are synthetic. Labels use the same fixed patterns, the model and underlying IDs are reused, and the settings are chosen after seeing the earlier records. This is a follow-up with two previously untested labels in this study. It has no independent replication. Results apply only to these strings and this model. They say nothing about the relative quality of languages, a company, a property system in service, photos or the frequency of mistakes in customer work. There is no random sampling, user study, cost assumption or significance test.
