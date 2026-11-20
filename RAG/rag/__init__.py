"""Modular local RAG package."""

from rag.assistant import RAGAssistant
from rag.chunk import Chunk
from rag.retriever import Retriever
from rag.generation import GeneratedAnswer, ResponseGenerator

__all__ = [
    "Chunk",
    "RAGAssistant",
    "Retriever",
    "GeneratedAnswer",
    "ResponseGenerator",
]
