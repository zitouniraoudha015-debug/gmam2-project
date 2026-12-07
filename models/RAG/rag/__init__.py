"""Modular local RAG package."""

from rag.assistant import RAGAssistant
from rag.chunk import Chunk
from rag.retriever import Retriever
from rag.generation import GeneratedAnswer, ResponseGenerator
from rag.embeddings import HashingEmbedder, OpenRouterEmbedder
from rag.vector_store import ChromaVectorStore, InMemoryVectorStore

__all__ = [
    "Chunk",
    "RAGAssistant",
    "Retriever",
    "GeneratedAnswer",
    "ResponseGenerator",
    "HashingEmbedder",
    "OpenRouterEmbedder",
    "ChromaVectorStore",
    "InMemoryVectorStore",
]
