# How many mistakes can two trials hide behind a tie?

Ahmadreza Samadi · 28 December 2026 · Twelve decisions · Version 1.0

## What the buyer tests

A supplier proposes sending only disagreements to a reviewer. Before testing that policy, ask which files both systems get wrong and in which direction. This exercise constructs two examples with the same totals. It then counts all pairs subject to the same three restrictions on errors. The comparison is an extension of the earlier twelve fictional files. It was designed after the cases were written.

A trial is a set of recommendations for the twelve files. A pair is ordered, so switching A and B counts as a different pair when the two response patterns differ. Two identical patterns are allowed. A shared error means matching yes or no decisions that contradict the supplied key. A disagreement or any unclear decision goes to review. The calculation ends at referral, before a reviewer takes action.

## Reconstruct the examples

Both examples keep trial A unchanged. Its wrong decisions are C28, K37 and D75.

| Example | Errors in B | Four referrals | Error outside the queue |
| --- | --- | --- | --- |
| Loading | C28 G53 N27 | K37 D75 G53 N27 | Both say yes on C28 |
| Property | R94 G53 D75 | K37 C28 R94 G53 | Both say no on D75 |

With binary answers, an item where exactly one system is wrong goes to review. An item where both are wrong stays outside the queue. With three mistakes per system and one shared mistake, that gives four referrals, one shared error and seven correct agreements. With unclear answers, classify each file directly. A pair of unclear answers also requires review.

### What changes in the records?

- [C28](en/C28.txt) ends in 23 twice. A count of 24 scans cannot establish a full load. [A82](en/A82.txt) ends in 24, so all planned IDs are present. Changing only the draft to match the lower count in [R94](en/R94.txt) leaves C28’s decision unchanged.
- [D75](en/D75.txt) has a verified photo for unit 304. An unverified caption points to 403. [S83](en/S83.txt) assigns the photo to 403 in the verified register, changing the decision. [N27](en/N27.txt) changes only the caption relative to D75.
- [K37](en/K37.txt) has an unsigned change to 86 doors. [V46](en/V46.txt) has a signed revision. The site request alone cannot change the approved order.

## Count the possibilities

Fix one wrong decision in each group and require every other answer to match the key.

| Group | Required error | Possible wrong files |
| --- | --- | --- |
| Loading | Unsupported approval | C28 or R94 |
| Construction | Unsupported approval | K37 or G53 |
| Property | Incorrect rejection | D75 or N27 |

There are two choices in each of three groups. That gives eight trials and 8 × 8 = 64 ordered pairs. Starting from a fixed A, each group with a different wrong file in B creates two referrals. To get four referrals, choose two of the three groups to change. There are three choices for each A and eight choices for A.

| Files referred | Pairs | Shared errors per pair |
| ---: | ---: | ---: |
| 0 | 8 | 3 |
| 2 | 24 | 2 |
| 4 | 24 | 1 |
| 6 | 8 | 0 |

Among the 24 pairs referring four files, eight share the loading error, eight share the construction error and eight share the property error. That gives 16 shared approvals without support and eight shared rejections despite support. The imbalance follows from the design, which assigns the approval error to two of the three groups. It provides no estimate of which failure is more frequent in practice.

[Review the 64 rows](review-pairs.csv). The first two columns identify which decisions are wrong in each trial. The remaining columns count and name the referrals and shared mistakes. In [review.py](review.py), the function `matrix()` constructs the eight trials. [The test suite](test_review.py) starts from all 4,096 binary response patterns and checks which ones satisfy the restrictions.

The separate [patterns table](patterns.csv) relaxes these three restrictions. Of the 4,096 patterns, 220 have nine correct answers. The **Opposite errors** example in the scorecard uses two of those 220 patterns outside the restricted set.

## Limits

These are deliberately chosen examples with a fixed key. No one ran a supplier system or observed a person reviewing its work. A trial score measures the recommendation alone. Check supporting evidence, real workflow costs and consequential mistakes separately. Public answer keys can be memorized. Use fresh, appropriately authorized cases before drawing a conclusion about a product. The examples and translations were prepared with AI assistance and have no independent review.
