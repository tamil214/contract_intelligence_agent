"""Retrieval-augmented generation over the Contract Intelligence corpus.

Chunking, embedding, vector storage (Chroma), and the retrieve-augment-
generate loop behind ``POST /ask``.
"""

from contract_intelligence.rag.chunking import Chunk, chunk_corpus, chunk_document
from contract_intelligence.rag.pipeline import AskResult, RAGPipeline
from contract_intelligence.rag.store import SearchResult, VectorStore

__all__ = [
    "AskResult",
    "Chunk",
    "RAGPipeline",
    "SearchResult",
    "VectorStore",
    "chunk_corpus",
    "chunk_document",
]
