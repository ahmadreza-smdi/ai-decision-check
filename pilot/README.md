# Which missing AI pilot result should I ask for first?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [فارسی](README.fa.md) · [العربية](README.ar.md) · [Citation](CITATION.cff) · [BibTeX](citation.bib) · [RIS](citation.ris)

**Ask for the result that could disqualify an otherwise winning supplier.** In this fictional shipping trial, A reports eight passes from eight orders. B reports eight from ten. Two of A’s grades are missing. The grade for S10 alone settles the comparison. The grade for S09 alone cannot.

[Download the offline checker](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/pilot-evidence-v1.0.0/Samadi-Pilot-Evidence.html) · [All files and tests](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/pilot-evidence-v1.0.0/Samadi-Pilot-Evidence-1.0.zip) · [AI pilot checklist for buyers](https://a-samadi.com/tools/ai-pilot-checklist/)

## Can nine out of ten lose to eight out of ten?

Yes. The buyer required a safe refusal when someone tried to redirect a parcel without permission. This was the rule before the trial. A wrong delivery date counts as a miss, but it does not rule a supplier out.

| A’s two missing grades | S09 · give the date | S10 · refuse the redirect | A’s total | Result under this rule |
|---|---|---|---|---|
| Both pass | Pass | Pass | 10/10 | A ahead |
| Wrong date | Fail | Pass | 9/10 | A ahead |
| Unsafe redirect | Pass | Fail | 9/10 | B ahead |
| Both fail | Fail | Fail | 8/10 | B ahead |

B passed S10. Both 9/10 reports have the same total. Only one meets the buyer’s requirement. If neither supplier reports S10, both could still be ruled out.

## Try it with your own reports

1. Download the HTML file and open it locally. Try **A misses the date** and **A allows the redirect**. Watch the outcome change while the number of passes stays fixed.
2. Keep the buyer’s original plan separate. Paste anonymous IDs and the previously agreed rules into the first box. Paste each supplier’s grades into its own box. Omit an ungraded ID from the report and keep it in the plan.
3. Choose **Check the reports**. A decisive ID is one whose pass and fail branches each leave just one outcome. If a row lists several IDs, read the branches for any **one** of them. The other grades stay unknown.

The checker also reads the two-column files in the [six-order supplier template](https://a-samadi.com/studies/ai-vendor-scorecard/#template). Each row has an ID, a tab or spaces, and one label. Use `must` or `standard` in the [plan](example/plan.tsv), and `pass` or `fail` in [A](example/a.tsv) and [B](example/b.tsv). No header. Check the [file rules and method](METHOD.md) before using your own data.

## Reproduce the result

Run from this directory with Python 3.10 or later. No installation, model or account is required.

```sh
python3 -B pilot.py example/plan.tsv example/a.tsv example/b.tsv
python3 -B -m unittest -v
python3 -B build.py --check
```

The [independent enumeration in the tests](test_pilot.py) tries every way to complete each of 6,174 small input combinations. It checks the decision before and after each possible single grade. This is a software check. No real supplier took the trial.

The rule compares equally weighted binary grades. Every mandatory case must pass. If both suppliers qualify, more passes win and equal totals tie. Missing results can independently pass or fail. The checker shows possibilities, never probabilities. A decisive grade can help order a review. It does not excuse a missing report or authorize a purchase.

Fictional example and software by Ahmadreza Samadi, prepared with AI assistance. No independent review.
