# Can a higher AI score let more errors past human review?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · AI vendor scorecard · 30 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

**Yes.** In this fictional trial an update raises one system’s score from 9 to 10 correct answers out of 12. The review queue falls from four files to one. The number of wrong decisions that bypass review doubles from one to two.

[Try the scorecard offline](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/review-overlap-v1.0.0/Samadi-Upgrade.html) · [Download the code and examples](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/review-overlap-v1.0.0/Samadi-AI-Vendor-Scorecard-1.0.zip) · [Inspect all 66 replacements](results.csv)

## Would you accept a shorter queue?

Two systems recommend yes or no on the same files. Only disagreements go to a person. The first system stays fixed at 9/12. Change its partner and score each recommendation against a verified key.

| Partner | Partner correct | Files for review | Wrong agreements | Files both get wrong |
|---|---|---|---|---|
| [Current](trial-loading.csv) | 9/12 | 4 | 1 | C28 |
| [Upgrade A](one.csv) | 10/12 | 1 | 2 | C28 and D75 |
| [Upgrade B](five.csv) | 10/12 | 5 | 0 | None |

Both upgrades fix two decisions and break one. Both get all four construction cases right. Both still approve one unsupported loading claim and reject one supported property claim. **What changes is whether the first system makes each mistake too.**

### Follow one decision

The verified photo register assigns a sea view to unit 304. An unverified caption says 403. May the listing for unit 304 mention the view? [Read D75](https://github.com/ahmadreza-smdi/ai-decision-check/blob/vendor-scorecard-v1.0.0/vendors/en/D75.txt) before looking at the answers.

- The key says yes. The first system says no. The current partner says yes, so a person sees the disagreement.
- Upgrade A changes its answer to no. Both systems now reject a supported claim. D75 disappears from review. The only remaining disagreement is K37.
- Upgrade B still says yes. It also spots the repeated scan of pallet 23 in [C28](https://github.com/ahmadreza-smdi/ai-decision-check/blob/vendor-scorecard-v1.0.0/vendors/en/C28.txt). The missing pallet 24 now reaches review.

Zero wrong agreements with Upgrade B still leaves five decisions unresolved. The exercise stops before any human intervention.

## Use your own pilot

1. Set the referral rule first. Use this scorecard only for two yes/no decisions per file with every disagreement sent to review. Handle abstentions, extra actions and missing answers separately.
2. Keep the same files and the same first system across versions. Establish the key independently. Use only anonymous IDs and decisions. Paste a plain comma-separated table into the [downloaded file](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/review-overlap-v1.0.0/Samadi-Upgrade.html) under **My own cases**.
3. Keep the header below. The four values are the verified answer, first system, current partner and proposed partner. Y approves and N rejects. Use 1 to 5,000 rows. IDs start with an English letter and contain up to 32 ASCII letters, digits, hyphens or underscores. The checker rejects duplicate IDs even with different capitalization. Do not quote fields or add spaces.

~~~csv
id,key,first,current,upgrade
D75,Y,N,Y,N
C28,N,Y,Y,Y
~~~

Compare the input IDs with your original plan. A file missing from every column cannot be detected from this table. Review the new errors and the IDs that left the queue. In particular, did an important mistake become an agreement?

## Check the numbers

For each disagreement exactly one binary answer is wrong. For each wrong agreement both are wrong. Add the two systems’ error counts, subtract the number of disagreements and divide by two. With three errors in the first system and two in the upgrade, one disagreement leaves (3 + 2 − 1) / 2 = 2 shared mistakes. The counts alone cannot identify D75.

Of the 66 ways to put two errors among 12 answers, 3 share both errors with the fixed system, 27 share one and 36 share none. These counts describe the possibilities, not probabilities. Only 27 of the 66 fix exactly two current errors and introduce one. Among those, just two meet the additional task constraints in the [analysis plan](Plan.md). Those are the examples above.

From the extracted folder with Python 3.10 or later, run the following commands. No packages, accounts or model keys are needed.

~~~sh
python3 -B scorecard.py one.csv
python3 -B scorecard.py five.csv
python3 -B scorecard.py --matrix
python3 -B test_scorecard.py
~~~

[Answer key](answer-key.csv) · [First system](trial-first.csv) · [Current partner](trial-loading.csv) · [Source code](scorecard.py) · [Checks](test_scorecard.py)

The three inputs are unchanged from [Twelve decisions](https://github.com/ahmadreza-smdi/ai-decision-check/blob/vendor-scorecard-v1.0.0/vendors/README.md). The labels H, F and M identify loading, construction and property. The test visits all 4,096 binary response patterns and checks every one with ten correct answers. The earlier cases were known when this follow-up was designed. No model or supplier ran these trials. No human performance, production error rate or savings were measured. Prepared with AI assistance, without independent review.

## Cite the comparison

Ahmadreza Samadi (2026). *Can a higher AI score let more errors past human review?* Version 1.0. [Versioned source](https://github.com/ahmadreza-smdi/ai-decision-check/tree/review-overlap-v1.0.0/vendors/upgrade) · [Citation file](CITATION.cff). Include the 12 fictional cases, the fixed first system and the disagreement rule when citing these results.
