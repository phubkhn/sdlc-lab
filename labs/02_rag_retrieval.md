# Lab 02 - RAG Retrieval, Citation, And Refusal

Duration: 60 minutes.

## Goal

Understand the RAG flow: ingest -> chunk -> retrieve -> compose -> cite. You will also learn to measure retrieval quality separately from answer quality.

## What You Need Before Starting

- Complete Lab 01 or at least read your problem brief.
- Know where the knowledge files live: `knowledge/`.
- Know where the golden cases live: `evals/cases.jsonl`.

## Step-By-Step

1. Run `make query`.
2. Read the response fields: `hits`, `score`, `citations`, and `grounded`.
3. Ask a question outside the knowledge base, for example:

   ```bash
   PYTHONPATH=src python3 -m ai_sdlc_lab query "How should I tune a GPU kernel?"
   ```

   The expected result is `grounded=false` with no citations.

4. Add a short section to `knowledge/api_timeout_policy.md`. Keep it simple, such as a note about retry ownership.
5. Rebuild the index by restarting the CLI command or by calling `POST /v1/admin/reindex` if the server is running.
6. Create one hard query and add it to `evals/cases.jsonl` before changing retrieval code.
7. Change the chunk threshold in `KnowledgeIndex._chunk_file`, run `make eval`, and record what changed.

## What To Observe

- Did retrieval hit the correct source file?
- Does the selected sentence actually support the answer?
- Do citations point back to the correct chunk?
- If two documents disagree, which source should win and where is that policy written?

## Beginner Notes

- A high-looking answer is not enough. The answer must be supported by retrieved evidence.
- A citation is useful only if it points to the sentence or section that supports the claim.
- Refusal is a feature. If the system does not have evidence, it should say so instead of guessing.

## Done When

- You can explain `hits`, `score`, `citations`, and `grounded`.
- You have seen one successful answer and one refusal.
- You have added or planned one new eval case.
- You know one reason chunking can improve or harm retrieval.

## Stretch

Add metadata such as `product`, `team`, and `effective_date`, then filter retrieval by metadata.
