# Can a property photo check pass when two listings are wrong?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Fictional example · 28 December 2026 · Version 1.0

[فارسی](README.fa.md) · [العربية](README.ar.md)

**Ahmadreza Samadi’s fictional test uses the same delivery twice. With the approved list, 2 of 4 files match their listing. With a list copied from the delivery, 4 of 4 match. A match tells you whether two records agree. Someone still has to verify what the photos show.**

A property team receives four files for two listings. Each folder has two files. Even the filenames match the order. The kitchen for 304 and the balcony for 403 have traded places. Both listings can use the same lobby photo.

[Download the offline checker](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/photo-files-v1.0.0/Samadi-Property-Photo-Check.html) · [Get the full example and tests](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/photo-files-v1.0.0/Samadi-Property-Photo-Check.zip)

| Reference used | Correct against this reference | IDs flagged |
| --- | --- | --- |
| Approved before delivery | 2 / 4 | 304 · 403 |
| Copied from the delivery | 4 / 4 | None |

[Keep this delivery fixed. Change the reference.](Start.html#en) · [Compare all six results](References.csv) · [Try the swap offline](index.html) · [Instructions for the checker](Guide.md)

## How do I check a supplier’s delivery?

Ask who approved the list linking each file to a property and when. Save that list before receiving the batch. Request one result per listing, including legitimate shared photos. For 304, look for the missing kitchen. For 403, look for the missing balcony. These are two misplaced files even though each creates a missing copy at one address and an unexpected copy at another.

The samples use text files in place of photos. No model was scored. A crop can change a file’s fingerprint. Check the original and the approved edit before accepting a replacement.

Read the short example in your language. Open the downloaded HTML file locally, or extract the ZIP and open `Start.html`. The browser comparison uses two folders. The saved reference is a separate Python option.

[Why nine new charts changed 819 file comparisons](STUDY.md)

## Keep a separate reference

With Python 3.9 or later, run these lines one at a time from the extracted files folder. The first saves a new reference outside the two inputs. The second uses the expected fingerprint for this exact example. It should report differences and exit with code 1. The last command checks all six results.

~~~sh
python3 -B register.py freeze examples/trusted approved.json
python3 -B register.py check approved.json 5d906056097cea37ad0bc9ded6655de89983b5aaa561e7376362a748bce1a2fb examples/swap
python3 -B compare_references.py --verify
~~~

On your own files, save the `reference_sha256` value separately when you approve the register. Use that value instead of the sample code. The program refuses to overwrite a saved file. A changed reference stops the check with code 2. A match returns 0. Keep IDs, fingerprints and reports private. The fingerprint alone cannot establish who approved a register.

[Read about property data enrichment](https://a-samadi.com/writing/property-data-enrichment.html)

[Evidence and limits](STUDY.md) · [Reference code](register.py) · [Study citations](reference-test.bib) · [RIS](reference-test.ris)

AI assisted with the code and translations. Independent review is pending.
