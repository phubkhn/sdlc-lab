# Lab 05 - Eval-Driven Development

Duration: 60-75 minutes.

## Goal

Turn every important failure into a regression asset. Use the scorecard as a quality gate instead of trusting demos.

## What You Need Before Starting

- Open `evals/cases.jsonl`.
- Open `src/ai_sdlc_lab/evaluation.py`.
- Have one retrieval or answer failure idea from Lab 02 or Lab 04.

## Step-By-Step

1. Run `make eval`.
2. Read `term_score`, `source_hit`, and `citation_ok`.
3. Create a paraphrased question that fails or is weaker than expected.
4. Add that case to `evals/cases.jsonl` before changing code.
5. Improve tokenizer, chunking, or ranking.
6. Run the full eval again.
7. Separate retrieval metrics from answer metrics. Do not hide a retrieval miss behind one overall score.
8. Record the decision and trade-off in `templates/adr.md`.

## Minimum Scorecard

- Retrieval: source hit rate, Recall@k, MRR, and latency.
- Answer: groundedness, citation precision, and expected-term or rubric score.
- Agent: task success, tool error rate, approval correctness, and policy violations.
- Operations: p95 latency, failure rate, and cost per successful task when a real model is used.

## Beginner Notes

- Add the failing case first. That proves the test would have caught the problem.
- Small eval sets are fine at the beginning, but they must include happy paths, edge cases, failure cases, and abuse cases.
- Evals are not only for models. They also protect chunking, ranking, policy, and tool behavior.

## Done When

- `make eval` passes.
- You understand what each metric is checking.
- You have added or drafted one new case.
- You have written an ADR entry for one quality or safety trade-off.

## Stretch

Add an evaluator for contradictory answers or citations that do not support the claim.
