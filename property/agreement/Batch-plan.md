# When different files point to one listing

Ahmadreza Samadi · 30 December 2026 · Local exploratory follow-up with AI assistance

The earlier exercise used the same text model and four labels on 900 fictional IDs per language. I have seen the aggregate results of the two new labels and the four-label rule, the number of distinct wrong destinations and selected individual mistakes. In particular, both wrong four-label results in English went to the same destination. That observation motivated this check. There is no independent registration or new model run.

Ask whether an agreement rule still makes mistakes if one destination can be taken by at most one source file in the batch. Use the complete batch of 900 distinct source files as the main comparison, separately for each language. Start with the four-label rule. For accepted files only, group by predicted destination. Send **every** accepted file in any group larger than one to review, including the first to arrive. Leave previously held files alone. Make the decision without comparing source and destination IDs or consulting correctness. Compare against source IDs only for scoring.

For each language report the original accepted, wrong and held counts. Add the number of repeated destinations, extra files for review, how many correct and wrong matches those include, and the final correct, wrong and held counts. Show the lowest numbered remaining error, if any. Report the two earlier pairs separately as secondary comparisons. Repeat for fixed groups of 100 consecutive cases in source order and for single-file groups. No random batching or post hoc choice of a preferred batch. Count each file once per comparison. These overlap and cannot be summed as independent trials.

A candidate collision is useful only when a batch should be one-to-one. Multiple legitimate files per listing, incomplete batches, reused IDs or duplicates in a feed need a different rule. Holding a file for review does not promise that anyone will resolve it correctly. This comparison measures no person, production traffic, image quality, model consensus or customer outcome. Use exact lookup when the unique trusted ID is available.
