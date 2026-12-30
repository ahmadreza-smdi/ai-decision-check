# How to replay the review screen

Ahmadreza Samadi · 30 December 2026 · Version 1.0.0

A reviewer receives a proposed change and limited space for supporting records. Compare a short recent history with a lookup keyed to the proposed order. The proposal supplies the key in all three conditions. No new tool calls are made. This analysis does not reconstruct the model's actual input, measure forgetting or determine what the customer wanted.

## Scope and provenance

The four retail files in [Sierra Research’s June 2025 archive](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final) accompany [Barres et al., τ²-bench](https://arxiv.org/abs/2506.07982). See [file names, pinned URLs and hashes](sources.json) and the [original license](Sierra-LICENSE.txt). Each configuration has 114 simulated tasks with four trials each. All use GPT-4.1 as simulated customer. The GPT-4.1 mini filename indicates base, the others default. Settings and proposal mixes differ. Do not rank the models by these results.

I previously counted [six types of proposed changes](https://github.com/ahmadreza-smdi/ai-decision-check/blob/approval-workload-v1.0.0/approvals/METHOD.md). Here I keep only three assistant calls with original item lists. These are return_delivered_order_items, exchange_delivered_order_items and modify_pending_order_items. Each call counts once even if repeated, rejected or parallel to another. The other three actions are outside this question. Of 1,824 simulations, 1,399 contained at least one of the 1,987 eligible calls. A task may occur many times and a conversation may contribute several calls.

The primary configuration, record selection rules and coverage definition were chosen before aggregating these comparisons, after working with the archive and inspecting a sample conversation. The examples below were chosen after analysis. The exercise is exploratory. AI assisted the analysis, code and translations. No independent review or endorsement is claimed.

## Match only records already returned

1. Walk saved messages in file order within one run. Match a tool reply to the earlier assistant call by its call ID. Use only successful get_order_details results and require agreement between the requested and returned order ID. There were 4,891 such records. Exclude 119 lookup replies flagged as errors, other tool outputs, proposed changes, user messages and any later results.
2. Before each eligible call, select the last record across orders, the last three across orders or the last record with the proposed order ID. Never use a reply from the same or a later message. Three means up to three successful records, including repeated orders. Record counts describe selections per proposal, with reuse counted again. This is a hypothetical interface.
3. An order match requires the proposed order ID. Coverage also requires a nonempty list of original item IDs with every occurrence present on one matching record. If the proposal lists an item twice, the record must have two units. Never combine partial records. Ignore replacement IDs and prices. The three-record method succeeds if any one record qualifies.

The coverage test can still pass on an expired record or a proposal for the wrong order. It does not check the customer's latest instruction, policy, identity, authorization, action success or cost. A real decision needs a current source and separate checks.

## Reproduce the counts

Extract the ZIP and open `Samadi-Order-Context.html` locally for a case-by-case comparison. JavaScript runs in the file. No account or network is required. Filter by outcome, configuration and trial. For the 14 incomplete proposals the tool displays all configurations together. The same data are available in CSV.

Run these commands from the extracted directory with Python 3.10 or later. No third-party packages are needed.

~~~sh
python3 context_audit.py
python3 -m unittest -v
~~~

To check the extraction as well, save all four original files listed in [sources.json](sources.json) under their listed file names in one folder. Pass the folder as the value of the optional flag.

~~~sh
python3 context_audit.py --traces ./originals
~~~

- [events.csv](events.csv) lists successful reads and eligible proposals only. The key is agent, trial and case. Trials and task numbers start at one. T024 means source task 23. Message numbers start at one and count every stored message. Slot 0 denotes a read reply. Positive slots count all assistant tool calls in a message starting at one. The pass flag is the whole run’s binary benchmark reward.
- O and I are local aliases for literal order and item identifiers in order of appearance in this filtered stream. They reset at every run. Only original items are encoded. They cannot be joined to aliases in a different study. Text and original identifiers are omitted.
- [proposals.csv](proposals.csv) adds prior record count, depth of the latest matching order (1 is newest and 0 means absent) and three fields per rule. Sent is the number of records selected. Order and covered are binary flags for the two tests.
- [summary.csv](summary.csv) aggregates each rule within each configuration for all proposals, run outcomes and the three action types. Divide covered by proposals for a rate. Added and lost compare the same proposals to the last record alone. These groups overlap. Do not sum across groups.

## Check the exceptions

For GPT-4.1, the three latest records miss 78 of 495 proposals. The closest matching record for 62 of them is fourth from the end, for 14 it is fifth and for two it is sixth. Selecting by order ID requires 495 record presentations versus 1,202 with the three latest. No human timing was performed.

Across configurations, 14 calls lack full coverage after matching. Two have no earlier successful lookup of the proposed order. In 12 cases the order matches, including one empty request and 11 others without all requested items and quantities. Six of these 14 occur in runs scoring one. For example, in GPT-4.1 mini trial 1, T022, O2 lists I5 to I8. The proposed exchange includes I7 and I12. The passed run alone does not tell a reviewer whether the displayed record covers that individual request.

As a counterexample to treating ID selection as universally best, imagine two successive records for the same order. Only the older one contains item X. For a request naming X, the three-record test can succeed while the latest matching record fails. The older evidence may be stale. This constructed case is covered by the [tests](test_context.py) and excluded from the counts.
