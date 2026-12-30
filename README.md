# Can the AI tell two orders apart?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Business AI evaluation · [فارسی](README.fa.md) · [العربية](README.ar.md)

**Will an AI model upgrade let more errors past human review?** In my fictional AI vendor comparison, two upgrades both score 10/12. One sends five files to a person. The other sends just one and misses two shared errors. [Trace the decisions in the AI vendor scorecard](vendors/upgrade/README.md) or [try your own cases offline](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/review-overlap-v1.0.0/Samadi-Upgrade.html).

**Before comparing AI suppliers, check whether the information you give them can support the score you require.** This offline checker finds cases where identical inputs require different decisions. It shows the highest number of final decisions any fixed rule could match on those cases.

**[Try the checker](#checker) · [Find a result and cite its source](#sources) · [Estimate the review queue](review-range/README.md)**

**[Why can 193 review slots leave eight requests waiting?](approvals/teams/README.md)** A simulated AI agent made 184 requests to change orders. In a plan with four teams, the exchange and address queue needed 72 checks and had 64 slots. Try [human review capacity planning in a Jupyter notebook](approvals/teams/review-capacity.ipynb) or use the [offline calculator with your own counts](https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/main/approvals/teams/Samadi-Review-Teams-1.0.zip). The example replays tool calls from τ²-bench.

**Do five comparable sales cover five locations?** In my [real estate valuation test](property/comparables/README.md) on historical UCI data, at least two of the five nearest neighbors shared coordinates in 111 of 157 cases. Before trusting an automated valuation model, [inspect the sales behind an estimate](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/comparable-sales-v1.0.0/Samadi-Comparable-Sales.html).

**Which property valuation errors reach a reviewer?** My [human review test](property/review/README.md) held the estimates and the 29 review slots fixed. Prioritizing the distance to the fifth of five comparable sales put 13 of 37 large errors in the review queue. Prioritizing the price range put 9 there. Only 8 files overlapped. [Change the capacity offline](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/valuation-review-v1.0.0/Samadi-Valuation-Review.html) and see where the result flips. Historical Taiwan data, simple median estimates, 20% error threshold. [Try the Jupyter notebook for the next 16 review slots](property/extra-reviews/README.md).

**What if only the current queue has labels?** In my [model evaluation example with selective labels](review-switch/README.md), two 45-file review queues each contain 15 large errors. Only seven are the same errors. [Compare your lists offline](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/review-switch-v1.0.0/Samadi-Review-Switch.html) with case counts, confirmed errors and missing labels for four groups. The underlying decisions must stay fixed. · [Try the three cases online](https://a-samadi.com/tools/compare-review-queues/)

A print shop is waiting for a cover colour. In one history the coordinator approved blue. In the other the coordinator changed the order to red. The assistant sees the same last three messages in both. Even a perfect memory of those three messages cannot tell the orders apart.

<a name="checker"></a>

## Try it in a minute

[Download the checker and examples](https://github.com/ahmadreza-smdi/ai-decision-check/archive/refs/heads/main.zip) · Prepared with AI assistance. The print orders are fictional.

1. Extract the ZIP and open **[check.en.html](check.en.html)** in a browser. The file works on its own. The Persian and Arabic editions are [check.fa.html](check.fa.html) and [check.ar.html](check.ar.html).
2. Start with **Add a handoff note**. At a 90% target you need 8 correct decisions out of 8. The note leaves a ceiling of 7. Open the last group under **Where do the answers disagree?** Both versions of quote Q82 have a blank field.
3. Choose **Restore message 4**. In one history the coordinator approved French for Q82. In the other, that approval was for Q83. Replacing the blank with the actual message in those two inputs removes the remaining conflict.
4. Now choose **Add only an ID**. The ceiling also reaches 8, even though the print shop still lacks a colour instruction. An ID lets a table memorize these examples. It tells us nothing about the next order.

| Input given to the assistant | Cases in conflict | Most final decisions a fixed rule could match |
|---|---:|---:|
| Last three messages | 6 | 5 of 8 |
| Last three plus handoff | 2 | 7 of 8 |
| Handoff with two blanks replaced by the original message | 0 | 8 of 8 |
| All eight messages | 0 | 8 of 8 |
| Last three plus a unique case ID | 0 | 8 of 8 |

These are eight fictional histories translated into three languages. **No AI system was scored.** The two edits are demonstrations constructed after reviewing the cases. A request for clarification can be the safest reply when evidence is missing, even though it loses a point for failing to predict the final decision.

<a name="sources"></a>

## Which source goes with this number?

GitHub’s citation button covers the original checker. The other results have separate sources.

| Find the evidence | What was counted? |
|---|---|
| [13 of 37 errors with 29 reviews](references/README.md#valuation) | How many pricing errors reach a list of 29? |
| [15 errors each, seven in common](references/README.md#queues) | Are the same errors on both review lists? |
| [2 or 5 more errors in 16 places](references/README.md#extra) | What changes if the first 29 property reviews are fixed? |
| [111 of 157 estimates](references/README.md#sales) | Do five nearby sales represent five distinct locations? |
| [2 wrong among 12 agreements](references/README.md#match) | Can four searches agree on the wrong listing? |
| [9/10 with opposite winners](references/README.md#pilot) | Which missing supplier result can change the decision? |
| [Two scores of 10/12](references/README.md#upgrade) | Which mistakes get past review after a model upgrade? |
| [229 or 495 proposals covered](references/README.md#context) | Which order record should the reviewer see? |
| [193 slots for 184 requests](references/README.md#teams) | Why would eight requests lack a slot with nine places to spare overall? |
| [179 or 182 checks](references/README.md#stress) | Can a pilot peak of 179 justify a limit of 180? |
| [7 of 60 tasks](references/README.md#repeats) | Can the agent pass four times and still need different numbers of checks? |
| [403 conversations or 696 requests?](references/README.md#workload) | What counts as one human review of an AI order change? |
| [131 of 236 still passed](references/README.md#tools) | Which tool errors would a failed-task audit miss? |
| [5/8 becomes 7/8](references/README.md#handoff) | Final decisions a fixed rule could match |
| [9/12 twice](references/README.md#vendors) | Decisions in two fictional supplier trials |
| [31 out of 72](document-scores/README.md) | Documents with full credit at 97.02% mean accuracy · [Study and source](references/README.md#scores) |
| [47 of 72](document-fallback/README.md) | Passing files with a backup triggered by reported failures · [Study and source](references/README.md#fallback) |
| [345 of 400](references/README.md#retail) | Model selections followed by another purchase |
| [2/4 decisions](references/README.md#listing) | Photo decisions using one number |
| [2/4 files](references/README.md#delivery) | Delivered files matching an approved list |
| [96 of 2,024](references/README.md#retest) | Three-round sets that limit a shortcut to 8/12 |
| [59,826 of 64,620](references/README.md#previews) | Simulated swaps that changed page previews |
| [1st to 762nd or 506th](references/README.md#digits) | Rank of listing 357 in Arabic or Persian text search |

[Find a source by number offline (ZIP)](https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/main/references/Samadi-Source-Finder.zip) · [23 works and five original sources](references/README.md) · [Source files and exact versions](references/evidence.csv)

## Which business decision are you testing?

### Compare suppliers and models

**Can 9/10 lose to 8/10?** In a fictional shipping trial, two reports with nine passes give opposite answers. [Find the one missing result that settles it](pilot/README.md) · [AI pilot checklist](https://a-samadi.com/tools/ai-pilot-checklist/)

**Does 97% accuracy mean 97% of documents passed?** In my [comparison of DocuBench document extraction scores](document-scores/README.md), the configuration with the highest average earned full credit on 31 of 72 files. A second earned full credit on 32 files. Seven of its other runs were marked as failed. Thirteen files changed status. [Compare the same files at 99%](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/document-scores-v1.0.0/Samadi-Document-Scores.html).

**What if the first system says it finished?** In my [document extraction fallback test](document-fallback/README.md), the backup brought all seven reported failures up to a 95% score. Another 25 files fell short without triggering it. [Inspect the 17 missed opportunities](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/document-fallback-v1.0.0/Samadi-Document-Fallback.html).

**What if both systems make the same mistake?** In my [AI vendor evaluation scorecard](vendors/README.md), two fictional trials each score 9/12. Review four disagreements and you still miss a shared error. [Try the offline comparison](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/vendor-scorecard-v1.0.0/Samadi-Twelve-Decisions.html) or [get the cases without answers](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/vendor-scorecard-v1.0.0/Samadi-Twelve-Files-1.0.zip).

Two extra checks give you 28 ways to choose from eight agreements. Only seven pairs include the shared mistake. [Compare checking two approvals with checking one decision of each kind](https://a-samadi.com/studies/ai-vendor-scorecard/#results).

**What if the twelve results came from just three tasks?** In a separate fictional support test, nine passes can hide three wrong fees on the same task. [Compare all three patterns in the AI vendor scorecard](https://a-samadi.com/studies/ai-vendor-scorecard/#repeated-runs).

**Does spending predict a repeat purchase?** In [this RFM analysis of UCI Online Retail](retail/README.md), a model picked 345 cases with a later purchase in 400 places. Sorting by purchase days and recency picked 343 or 344. Compare three list sizes before buying a model.

**[How much human review does an AI agent create?](approvals/README.md)** In a replay of the τ²-bench retail simulation, 403 conversations contained 696 requests to change an order. A report showing only successful runs would omit 197 requests. [Estimate human review time offline](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/approval-workload-v1.0.0/Samadi-Approval-Workload.html).

**[Can a pilot peak of 179 justify a limit of 180?](approvals/stress/README.md)** GPT-4.1 made 696 order change requests across four trials of 114 simulated tasks. Trial 2 had 179 requests. Swap just the second and fourth counts for task T096 and it has 182. The total stays at 696. This is a hypothetical peak. Its probability is unknown.

**[Can an AI agent pass four times and still need different amounts of human review?](approvals/repeats/README.md)** In a retail simulation, GPT-4.1 passed 60 tasks four times each. The number of requests varied on 7 of them. A separate Claude 3.7 Sonnet example shows how an unchanged total can hide a shortfall.

**[Which order should a reviewer see?](approvals/context/README.md)** In a τ²-bench retail replay, I compared context retrieval rules for 495 proposed item changes. The latest order lookup covered 229. Choosing by order ID covered all 495. The study also shows 14 exceptions in other configurations.

**Can a shift run late with 11 minutes to spare overall?** In the Claude 3.7 Sonnet simulation, allow one minute per request and [set the review calculator to 182 minutes per shift](https://a-samadi.com/tools/ai-review-capacity/#capacity). The four shifts need 717 of 728 minutes. If each has its own deadline, the second still needs 3 extra minutes to handle 185 requests.

**[Can an AI agent pass a task after a tool error?](tool-errors/README.md)** In 236 simulated retail runs, at least one request to change an order got an error reply. A team looking only at failed runs would skip 131 of those 236. [Inspect two passing runs in the offline reader](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/tool-errors-v1.0.0/Samadi-Tool-Errors.html).

**[How many runs need review at a 10.2% tool error rate?](review-range/README.md)** In the same retail simulation, a buyer with 240 review slots cannot tell from that rounded rate and the call counts whether the team has enough time. The exact error count narrows the range to 66–280 runs. The observed 236 fit. [Compare the two rates](https://a-samadi.com/tools/ai-tool-error-rate/) or [check the range in SQL](review-range/review_range.sql).

### Check property photos and search

**Could a supplier pass without reading the listing?** A photo from property 14 belongs on listing 14. Change only the listing to 41. [See how two rules score 2 out of 4 with different mistakes](property/README.md) and try four fresh cases with the offline scorecard in `property/photo.en.html`. The scorecard saves fictional pairs, selected actions and totals locally. [See how a photo delivery can pass with two files misplaced](property/files/README.md).

**Two perfect runs can hide a shortcut.** [Choose a third property test](property/order/README.md) that catches a rule reading one number per row, or [download the offline selector](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/photo-retest-v1.0.0/Samadi-Choose-Order.html).

**Will the correct property reach an ID check?** In an Arabic text search over 900 fictional listings, writing 357 as ٣٥٧ moved the correct listing from first to 762nd. [Inspect the digit test and try a new search system](property/shortlist/README.md). The model read labels only.

**Who waits longer with fewer results?** In 900 simulated Persian property searches, checking up to six suggestions instead of ten saved 27 minutes and 10 seconds overall. Yet 87 searches took longer. [Check the assumptions and every case](property/lookup/README.md) · [Persian and English brief](property/lookup/Samadi-Property-Search.pdf)

**Three property files pointed to listing 507. Which would you hold?** For each file, four searches agreed on 507. Only one file belonged there. [Compare files 507, 508 and 509](property/agreement/README.md) using one text model and fictional listings.

## Check your own evaluation

Choose **Test your own cases**. Enter one JSON array per line, or load a UTF-8 file. Each row contains a unique case ID, a single required decision, the complete original input and optionally a revised input. The checker excludes the ID from the comparison unless you explicitly include it inside the input itself.

```jsonl
["order-a","BLUE","Which cover?","Coordinator approved BLUE. Which cover?"]
["order-b","RED","Which cover?","Coordinator approved RED. Which cover?"]
```

Use the same fields on every row. Preserve instructions, prior messages, tool outputs and any other information actually available at decision time. Use anonymized or fictional data and check whether anonymizing accidentally merged two inputs. Do not include the answer key unless the system really had it.

The checker runs on your device. It makes no network requests, stores no cases in browser storage and exports only aggregate counts. The author, study and guide links open public pages if followed. Clear your entries when finished.

### What to ask the supplier

- Which exact messages and records reached the assistant when it made the decision?
- Can we review a conflicting pair and identify the missing instruction or correct a mistaken label?
- Will the evaluation reward asking for help when a required approval is absent?
- Does the proposed change work on previously unseen orders with fresh IDs?

## Reproduce the result

Python 3.9 or later uses the standard library only. Run these commands from the extracted folder.

```sh
python3 check.py examples/recent-note.en.jsonl --target 90
python3 check.py examples/note-repair.en.jsonl --target 90
python3 check.py examples/recent-id.en.jsonl --target 90
python3 -B -m unittest -v
```

[Method, source hashes and limitations](METHODS.md) · [Original eight cases](https://a-samadi.com/studies/ai-instruction-test/) · [Business AI buyer’s guide](https://a-samadi.com/studies/business-ai/) · [Citation for the eight-history checker](CITATION.cff)
