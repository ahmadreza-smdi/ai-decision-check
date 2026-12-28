# Did each listing get the right files?

Ahmadreza Samadi · 28 December 2026 · Version 1.0

[Open the offline checker](index.html) · [فارسی](Guide.fa.md) · [العربية](Guide.ar.md) · [Study method](STUDY.md)

**Try the swap first.** A property manager approves two files per listing. The same lobby file belongs on both listings. The supplier keeps the names, the counts and the complete collection of files. The kitchen and balcony files trade places. The checker finds one missing and one unexpected copy for each listing. Those four differences describe two displaced files.

## A five-minute test for a supplier

1. Prepare a small, approved reference folder. Take an independent copy of the proposed delivery before publication. Keep the two folders separate and unchanged. Use codes instead of people’s names. Confirm which register and ID system you are using.
2. Open index.html locally. Select **Compare your folders**. First choose the parent folder called trusted under examples. Then choose swap. Compare. Open each difference to see the file names and SHA-256 fingerprint. The sample files are plain text. The same comparison works on images.
3. Try rename, copy, edit and missing. Renamed files can pass. A second lobby copy cannot replace a balcony. An edited copy needs review. No copy for 403 can be supplied by 304.
4. Ask the supplier to run the same five cases on a test delivery. Have them identify the affected IDs and explain how they handle an approved image change before allowing any correction.

| Delivery | Counts per ID | Same files combined | Exact copies by ID | Copies missing | Unexpected copies |
|---|---|---|---|---:|---:|
| swap | Yes | Yes | No | 2 | 2 |
| rename | Yes | Yes | Yes | 0 | 0 |
| copy | Yes | No | No | 1 | 1 |
| edit | Yes | No | No | 1 | 1 |
| missing | No | No | No | 2 | 0 |

## Folder layout

Each root holds one direct subfolder per ID. Put files directly in that subfolder. Choose the root on each side.

```text
trusted/304/kitchen.jpg       delivered/304/kitchen.jpg
trusted/304/lobby.jpg         delivered/304/lobby.jpg
trusted/403/balcony.jpg       delivered/403/balcony.jpg
trusted/403/lobby.jpg         delivered/403/lobby.jpg
```

These names illustrate the structure. Use only material you are allowed to inspect. Every ordinary file counts regardless of extension, including any sidecars. Do not select your whole library. Use a staged local folder without cloud placeholders, secrets or links. Empty folders have no assignments. Each side needs at least one file. IDs have 1–64 characters. Use Latin letters, digits, hyphens and underscores, beginning with a letter or digit. Capitalization and leading zeros matter. The identifiers 304, ٣٠٤ and ۳۰۴ remain different.

The browser needs folder selection and local Web Crypto support. A browser may call folder selection an upload. The HTML has no remote requests or external dependencies. It reads one file at a time into memory. For large files or unavailable browser features use the streaming Python version. A browser can omit entries or follow links without exposing that fact to the page. Only the files presented by the browser are checked. Empty files, unexpected directories and hidden files that reach the checker stop the scan. Finder’s .DS_Store files are counted separately and excluded.

## Reading the result

- **Missing** means fewer copies at this ID than the register lists.
- **Extra** means this ID already allows the file, but fewer copies.
- **Known under another ID** means the file occurs elsewhere in the reference. The listed IDs are possible matches. They do not prove where the file came from.
- **Unseen** means the content has no exact match anywhere in the reference. A legitimate crop, export or metadata edit can cause this.

Do not add missing and unexpected counts to estimate separate mistakes. With duplicates, the checker lists all relevant filenames because it cannot identify which copy is the original. It never edits, moves or approves a file. It cannot verify the register itself, the property in a photo, rights, permissions or visual similarity. No AI model runs.

## Local use with Python

Python 3.9 or newer, standard library only. From the extracted folder, run the following commands individually.

```sh
python3 -B check_files.py examples/trusted examples/swap
python3 -B check_files.py examples/trusted examples/rename
python3 -B test_files.py
python3 -B recount.py
```

The first command deliberately returns 1 for differences. The second returns 0 for an exact match. Input or file errors return 2. The checker writes JSON to standard output. It does not create reports unless you redirect output. JSON and browser downloads include IDs, file names and fingerprints. Treat them as private. Clear selections after use. Clearing does not delete a saved report.

AI assisted with the analysis, code and translations. Independent review, native-language review and testing of actual browser folder controls remain open.
