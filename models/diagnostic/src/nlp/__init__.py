"""
NLP package root.

Purpose: shared multilingual NLP primitives (embeddings, future language
detection, entity resolution helpers) used by news_intelligence modules.
Kept separate from news_intelligence because embeddings are also needed
by the future rag/ module, not just deduplication/classification.

Status: embeddings.py IMPLEMENTED (local model loading + encoding).
Everything else in this package is NOT YET CREATED.
"""
