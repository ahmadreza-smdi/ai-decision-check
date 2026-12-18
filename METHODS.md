# Checking an evaluation for conflicting decisions

Ahmadreza Samadi · Version 1.0

## What is the best possible score here?

For every exact input, count the occurrences of each required decision. Keep the largest count. Sum the retained counts across all distinct inputs to obtain the maximum number of matches on this file.

A fixed rule gives just one decision for a given input. It cannot match more than the most frequent decision within that group. A lookup table that always returns a most frequent decision attains the bound on the file, including when labels tie. A table constructed with the answers has no claim to generalize. Different inputs may contain irrelevant differences. Identical inputs can also reveal labeling mistakes.

For a target of `p` percent over `n` equally weighted cases, required matches are `ceil(n × p / 100)`. The shortfall is the positive difference between required and maximum matches, or zero when the maximum meets the target. For 8 examples, 87% needs 7 matches and 88% needs 8. Use a threshold appropriate to your decision. 90% is illustrative.

The result is conditional on complete logged inputs, one fixed output per input, a single target decision per case and equal weights. It ignores supporting citations, costs, safety and unequal consequences. Extra tools, hidden instructions, memory or row order could change what a system knows. Independent random replies may exceed the count in one run. If their distribution depends only on the input, their expected number of matches cannot beat the most frequent label within each group.

## How to read the pair counts

Compare every unordered pair of rows with different required decisions. Count a conflict when the inputs match exactly. If both input versions are present, distinguish pairs that separated, remained together or joined. A pair can move in only one direction. A case can occur in many pairs.

```jsonl
["1","BLUE","x","a"]
["2","RED","x","b"]
["3","BLUE","y","b"]
```

Both versions can match two of the three decisions. Rows 1 and 2 have separated. Rows 2 and 3 now conflict. A flat total can conceal a newly introduced problem.

The [Python implementation](check.py) uses label counts to calculate the number of discordant pairs per input as `(group size² − sum of squared label counts) / 2`. The [browser implementation](engine.js) adds the number of previous cases with different labels as each row arrives. Intersecting groups across the two inputs gives the conflicts present in both. The [tests](test_check.py) also enumerate all 4,096 binary four-row tables and compare with every possible deterministic rule on their inputs.

## Rebuild the examples

The source is Ahmadreza Samadi’s [instruction study](https://a-samadi.com/studies/ai-instruction-test/). Save its [original download](https://a-samadi.com/studies/ai-instruction-test/handoff-test.zip) locally. Run the following command with a new output directory.

```sh
python3 from_study.py handoff-test.zip reconstructed
```

Expected ZIP SHA-256 is `c147fd95d026a222623531afb76877d60c7f85180bc3ec9cb8be9ced65c3f6dd`. The [reconstruction script](from_study.py) checks all 72 prompt digests before producing the files. It joins prompts to answer keys by ID, groups them by job and history within language and takes `full_decision` for every target. This tests agreement with the full file. Use the original study’s `expected` and `message` fields to judge what the assistant was entitled to say from the information shown.

- `recent-note` compares the last three messages against the published handoff plus those messages.
- `note-full` compares the published handoff view with all eight messages.
- `note-repair` replaces the blank handoff line for Q82-A and Q82-B with the respective original M4 line. The other six inputs stay unchanged. This was chosen after inspecting the examples.
- `recent-id` appends a newline, `ID ` and a unique case identifier to each recent input. This control shows how trivial differences break exact grouping.

Neither reconstruction nor analysis calls a model. The three translations represent the same eight histories. The study is too small and artificial to estimate how often conflicts arise in production.

## Input and output

Use UTF-8 JSON Lines. An initial UTF-8 BOM is optional. Empty lines are skipped. Fields are nonempty strings. ID and decision lengths are limited to 80 and 120 Unicode code points. The checker accepts up to 4,096 records and 4 MiB. Escape embedded newlines as `\n`. Comparisons use exact decoded strings without trimming, case folding, Unicode normalization or semantic matching. Include the full context in the input field. Two different IDs alone do not change the score.

`python3 check.py -` reads standard input. Output contains aggregate counts only. Append `--fail-below` for exit code 1 when the last supplied view cannot reach the target. Invalid input returns 2. A zero exit code with this option means the bound permits the target. Actual performance needs separate testing.

The browser files embed their scripts, examples and fonts. [Sora and Vazirmatn font notices](OFL.txt) apply to the fonts. The linked external study and guide are optional.
