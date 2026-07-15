# RAG Practice Playbook

## Source Register

Every knowledge source needs a source owner, access control list, version, freshness SLA, and retention policy. Do not index documents that have unclear access rights or no owner responsible for quality.

Chunks should keep metadata such as source, section, version, and ACL so retrieval can filter by permission and citations can be traced back to the original document.

## Retrieval

Evaluate retrieval separately from answer generation. Useful metrics include Recall@k, MRR, source hit rate, and latency. Hard queries should go into the golden set instead of being tested only through a few pleasant demo questions.

Hybrid retrieval and reranking should be added only after a measured lexical or vector baseline is not good enough. Every chunking, embedding, or ranking change must run the evaluation set again.

## Grounded Answer

Answers should include citations for important claims and refuse when evidence is insufficient. Groundedness checks whether a claim is supported by context; citation precision checks whether a citation points to the relevant evidence.

RAG does not automatically solve freshness, permissions, or conflicting documents. You need an explicit policy for source priority, document version, and how uncertainty is shown.
