# How can an AI agent send 184 requests to 193 review slots and still leave eight waiting?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 30 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

**The exchange and address team needed 72 checks and had 64 slots.** Other teams had 17 slots left, but none could take those eight requests. This is Ahmadreza Samadi’s human review capacity test using simulated order changes from τ²-bench.

[Download the offline calculator, notebook and data (ZIP)](https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/main/approvals/teams/Samadi-Review-Teams-1.0.zip) · [Read the Jupyter notebook](review-capacity.ipynb) · [Method](METHOD.md)

## Follow the eight requests

A retailer plans for one batch at a time. Each team can check at most two kinds of changes. Payment changes always have a separate queue. Count one slot for each attempted change, including retries. In this example I left out GPT-4.1 mini’s third batch, planned with the other 15 and tried the omitted batch against that plan.

| Fixed review queue | Slots | Requests | Short |
|---|---:|---:|---:|
| Cancellations and changes to items before dispatch | 76 | 67 | 0 |
| Exchanges and address changes | 64 | 72 | 8 |
| Returns | 51 | 44 | 0 |
| Payment changes | 2 | 1 | 0 |
| Total | 193 | 184 | 8 |

The [third batch](batches.csv) had 50 exchanges and 22 address changes. That one queue was eight short. The other queues had 9, 7 and 1 unused slots. Ask a supplier which team could actually take the next exchange.

## Would you find the same problem in another batch?

I repeated the exercise with [each of 16 batches](omissions.csv) left out in turn. Total slots covered total requests every time. **Five of the 16 tests ran short in a queue.** These are repeated simulations of the same tasks. The fraction does not predict the next batch.

With all 16 batches available for planning, the best fixed plan pairs exchanges with returns. It needs 197 slots per batch. The largest batch has 190 requests. A separate team for each of the six types would need 206 slots in total. [Compare the 52 groupings](plans.csv). Only 26 meet the two-type limit.

## Try your counts

1. Extract the ZIP. Open **Samadi-Review-Teams.html** locally. Switch from the omitted batch to all batches and watch which two types share a queue.
2. Select your own counts. Paste only the six numbers per batch in the order shown, then choose a test batch. The calculator runs offline.
3. Check permissions and measure real handling time. A slot assumes equal work for every request. The study measures neither staffing nor waiting times.

Credit the original source too · [Barres et al. (2025)](https://arxiv.org/abs/2506.07982v1) · [Original retail simulations](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final)

[Use a different approach when review slots are fixed per task](https://a-samadi.com/tools/ai-agent-review-budget/) · [Cite the analysis and original benchmark (RIS)](https://raw.githubusercontent.com/ahmadreza-smdi/ai-decision-check/main/references/by-result/teams.ris)

Prepared with AI assistance. No independent review.
