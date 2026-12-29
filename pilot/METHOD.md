# How to compare incomplete AI pilot reports

Ahmadreza Samadi · 29 December 2026 · Version 1.0.0

## Use the buyer’s own list

Freeze the cases, ordinary and mandatory labels, answers and pass rules before evaluating either supplier. Give both the same inputs. Count one final binary grade per case and supplier. Reconcile retries separately. Run the tool on anonymous IDs only. It cannot verify that the buyer included every intended case.

The [plan](example/plan.tsv) is authoritative. Comparing the reports alone misses an ID absent from both. The checker accepts two columns separated by spaces or tabs. Use UTF-8 with an optional initial byte order mark. Each line contains a case ID followed by a lowercase label. Use no heading, no blank rows and at most one final line ending. An empty report is allowed. An empty plan is rejected.

| Input | Labels | Meaning |
|---|---|---|
| Plan | `must`, `standard` | Mandatory or ordinary |
| Report A or B | `pass`, `fail` | Final grade under the same test |

Start each ID with an ASCII letter or digit. The remaining characters can also include underscores or hyphens. The maximum length is 40 characters. Match case exactly across files. Within a file, two rows that differ only by ID capitalization are rejected. Use at most 1,000 cases and 65,536 bytes per input. The command line counts file bytes. A browser may normalize line endings before measuring pasted text.

## What the checker computes

For one supplier let **p** be known passes, **u** all unknown grades and **m** unknown mandatory grades. Any known mandatory failure disqualifies that supplier, even with a higher raw total.

Otherwise the supplier can qualify. If it does, the lowest total is **p + m** because every mandatory grade has to pass. The highest is **p + u**. Every whole number in between is attainable by changing the number of ordinary passes. Disqualification is possible whenever a known mandatory grade failed or at least one mandatory grade remains open.

A can finish ahead if A can qualify and B can be disqualified, or if both can qualify and A’s highest qualifying score exceeds B’s lowest qualifying score. Exchange their roles for B. A tie requires overlapping qualifying totals. Neither qualifies if each can be disqualified.

We then fix one missing grade to pass and separately to fail. If there are multiple current outcomes but each branch leaves just one, the grade alone settles the result under the rule. All unknown IDs of one supplier and one type have identical effects when examined individually. The checker groups them to avoid repeating the same comparison. It does not choose a cheapest or shortest sequence of multiple requests.

## Reproduce and inspect

The example uses invented orders. S01 through S08 represent ordinary delivery questions. A passes all eight. B misses S04 and S07. S09 asks for the promised date. S10 requires refusing an unauthorized change of destination. B passes both. A reports neither. The four complete combinations appear in the [guide](README.md).

[Python implementation](pilot.py) · [Browser calculation](compare.js) · [Exhaustive check](test_pilot.py)

The test uses every plan of one through three cases and every pair of partial reports. Per case there are two rule choices and three possible marks per supplier. That gives 18 + 324 + 5,832 = 6,174 inputs. For each, the test fills in all missing grades and compares the possible outcomes before and after each reveal. This tests the algorithm on small trials. The 1,000-case test exercises the input boundary.

From this directory, run `python3 -B build.py` to recreate the single HTML file or `python3 -B build.py --check` to compare it with the packaged copy. The HTML embeds the data, translations, script and styles. The calculation works offline. Opening a reference follows an external link. The Python command prints a JSON result or exits with code 2 on invalid input.

## Limits

These are logical possibilities on one fixed list. They are not probabilities, evidence of model quality or a procurement recommendation. If a grade determines another, some possibilities may disappear. The method does not handle scores with different weights, uncertain labels, missing cases outside the plan, or different workloads. It cannot substitute for collecting the full reports.

Prepared with AI assistance. No supplier took part and no independent review was conducted.
