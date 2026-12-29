# How to audit tool errors in passing runs

[English](README.md) · [فارسی](README.fa.md) · [العربية](README.ar.md) · [Version 1.0.0](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/tool-errors-v1.0.0)

## Question and scope

This follow-up to the [order workload study](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/approval-workload-v1.0.0) asks how many runs scoring 1 include an error reply to at least one of six order-change tools. The question and the condition for a later unflagged response were written before tabulating the flags for this follow-up. The two examples and the audit coverage framing were selected after the count. The analysis uses the same archived simulations as the earlier study. It is not a new model test.

All four June 2025 retail files are from the [pinned Sierra Research archive](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final) for [τ²-bench](https://arxiv.org/abs/2506.07982). See [input names, URLs and SHA-256 digests](sources.json) and the [source license](Sierra-LICENSE.txt). Each configuration uses the GPT-4.1 user simulator for 114 tasks with four runs per task. The mini filename says “base”, the others “default”. The 1,824 observations reuse tasks, so treat percentages as descriptions of this archive. There is no independent validation against customer outcomes.

## Matching requests to replies

Use the original reward of 1 for a pass and 0 for a failure. Scan messages in array order, starting at position 1. Match the assistant's call ID to the tool reply ID inside that run. Require a later reply with a Boolean error flag. The script rejects duplicate, out-of-order or unpaired order-change calls. It ignores lookups, calculations, reasoning, profile changes, transfers and text proposals. Unknown tools stop the recount. The six [tool names](https://github.com/sierra-research/tau2-bench/blob/9daa383b5fe51615248e320759c86a9e100ba5fa/src/tau2/domains/retail/tools.py) map to the following codes.

| Code | Original tool |
| --- | --- |
| cancel | cancel_pending_order |
| exchange | exchange_delivered_order_items |
| return | return_delivered_order_items |
| address | modify_pending_order_address |
| items | modify_pending_order_items |
| payment | modify_pending_order_payment |

## Read one row

In [runs.csv](runs.csv), trial is the archived trial plus one. T014 means archived task 13. The case and trial repeat across configurations. Use all three keys. Each event in the last field has five parts separated by colons. A vertical bar separates events.

`17:18:1.return:1:1|19:20:1.return:2:0`

1. The first request appears at message 17 and its reply at 18.
2. The order number, assigned locally by first appearance of the literal identifier, is 1. The tool requests a return.
3. The next number is the local input group. Two requests share a group only if their tool and parsed arguments are equal after sorting JSON object keys. Lists retain order. The group changes from 1 to 2 here.
4. The last number is the reply's error flag, 1 for true and 0 for false.
5. The second request is sent at message 19, after the first reply. Its reply at 20 has no error flag. Neither the reason for the different inputs nor the final order state is encoded.

Two calls issued together share a send position. An unflagged reply to a parallel call cannot count as a later request. The script never exports dialogue, raw arguments or original order IDs.

## Counts and denominators

The [results](results.csv) include all configurations pooled and separately, all rounds pooled and separately, and all, passing and failing runs. Choose one group before counting. Adding the overlapping totals will double count.

* **runs** includes rows with no order request. **with_requests** excludes those empty rows. **with_errors** counts a run once if any included reply has an error flag.
* **requests** and **errors** count individual requests and their flagged replies. For example, 131 passing runs contained 148 flagged replies. These are different units.
* **later_unflagged** counts a flagged reply once if a new request of the same type on the same within-run order was sent after the reply and received an unflagged response. **identical_arguments** requires the same input group too. Multiple flagged replies can have the same later match. No inference of recovery or customer intent follows.
* **9.9%** is 131 / 1,324 passes. **11.1%** is 131 / 1,177 passes with a change request. **55.5%** is 131 / (131 + 105) runs with a flagged reply. Even a complete review of these 236 runs could miss problems that have no flag.

## Reproduce locally

Extract the [ZIP](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/tool-errors-v1.0.0/Samadi-Tool-Errors-1.0.zip). From its folder, use Python 3.10 or later. No third-party packages or internet connection are required to audit the included CSV.

```sh
python3 -m unittest -v
python3 audit.py > recount.csv
python3 audit.py --input example.csv
```

Compare recount.csv to results.csv. The four fictional rows in [example.csv](example.csv) contain three runs with requests, two runs with errors, five requests, two error replies and one later unflagged match. For another file, use the same header and one row per run. Use anonymous letter-led labels and a positive round number. Leave the events field empty when there was no request. Number orders and input groups from 1 in order of appearance within each run. Include only the six action codes above. A separate input checks structure and duplicate keys, but cannot tell if you omitted a run.

To rebuild from source, save the four files listed in [sources.json](sources.json) under their exact names in a local directory named archive. The script checks their sizes and hashes before reading them. Compare rebuilt.csv with runs.csv.

```sh
python3 audit.py --archive archive > rebuilt.csv
```

[Open the offline reader](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/tool-errors-v1.0.0/Samadi-Tool-Errors.html) to inspect the 236 runs with flags. The HTML embeds all 1,824 coded rows and two local fonts under the [font license](OFL.txt). It never requests data over the network. The reference links open external pages only when selected. The reader shows the published archive. Use the command line for a separate CSV.

Cite [Ahmadreza Samadi's analysis](CITATION.cff) for these counts and the [benchmark authors](https://arxiv.org/abs/2506.07982) for the underlying simulations. Prepared with AI assistance.
