
from dataclasses import asdict
from pathlib import Path
from typing import Iterable, Optional

from rag.checkpoints import save_checkpoint
from rag.config import TokenBudget
from rag.config import HybridWeights
from rag.indexer import RAGIndex
from rag.retriever import Retriever
from rag.query_analysis import analyze_query
from rag.generation import ResponseGenerator
from rag.embedding_sync import sync_embeddings


class RAGAssistant:
    def __init__(
        self,
        root: Path,
        state_dir: Optional[Path] = None,
        weights: Optional[HybridWeights] = None,
        embedder=None,
        vector_store=None,
        source_file: Optional[Path] = None,
        additional_files: Optional[Iterable[Path]] = None,
        *,
        read_only_index: bool = False,
    ):
        self.index = RAGIndex(
            root,
            source_file=source_file,
            additional_files=additional_files,
            read_only=read_only_index,
        )
        self.embedder = embedder
        self.vector_store = vector_store
        try:
            self.retriever = Retriever(
                self.index.db, weights=weights,
                embedder=embedder, vector_store=vector_store,
            )
        except Exception:
            self.index.close()
            raise
        self.state_dir = state_dir or self.index.output_dir / ".rag_state"
        self.generator = ResponseGenerator()

    def sync_embeddings(self, batch_size: int = 64, progress=None) -> dict:
        """Embed new chunks into the vector store and drop removed ones."""
        if self.embedder is None or self.vector_store is None:
            raise RuntimeError("No embedder / vector store configured")
        return sync_embeddings(
            self.index.db, self.embedder, self.vector_store,
            batch_size=batch_size, progress=progress,
        )

    def ask(
        self,
        query: str,
        model_router,
        top_k: int = 8,
        budget: Optional[TokenBudget] = None
    ) -> dict:

        active_budget = budget or TokenBudget(
            context_tokens=12000
        )

        categories = self.retriever.route_categories(query)
        analysis = analyze_query(query)

        chunks = self.retriever.retrieve(
            query,
            top_k=top_k,
            categories=categories,
            token_limit=active_budget.content_limit(),
        )

        missing_years = []
        available = self.retriever.available_years()
        if analysis.years:
            missing_years = [
                year for year in analysis.years
                if year not in available
            ]
        closest_by_request = {
            year: self.retriever.closest_available_year(year)
            for year in missing_years
        }
        enhanced_query = query
        if missing_years:
            closest_text = ", ".join(
                f"{year} -> {closest_by_request[year]}"
                for year in missing_years
                if closest_by_request[year] is not None
            )
            enhanced_query = (
                f"{query}\n\nUnavailable requested reporting years: "
                f"{', '.join(map(str, missing_years))}. "
                f"Closest available periods: {closest_text or 'none'}. "
                "Do not substitute an unavailable year as exact requested data."
            )
        generated_query = enhanced_query
        try:
            generated = self.generator.generate(
                query=generated_query,
                chunks=chunks,
                model_router=model_router,
                missing_years=missing_years,
                closest_available_years=closest_by_request,
            )
            content = generated.answer
            return {
                "answer": content,
                "categories": categories,
                "sources": [asdict(chunk) for chunk in chunks],
                "references": [
                    {
                        "number": reference.number,
                        "chunk_id": reference.chunk_id,
                        "document_name": reference.document_name,
                        "file_path": reference.file_path,
                        "line_start": reference.line_start,
                        "line_end": reference.line_end,
                        "reporting_years": reference.reporting_years,
                        "source": reference.source,
                    }
                    for reference in generated.references
                ],
                "context_chunk_ids": generated.context_chunk_ids,
                "model": getattr(model_router, "last_model", None),
                "query_analysis": asdict(analysis),
                "missing_years": missing_years,
                "closest_available_years": closest_by_request,
                "retrieval": dict(self.retriever.last_retrieval_info),
            }

        except RuntimeError as exc:

            if "No OpenRouter model" not in str(exc):
                raise

            checkpoint = save_checkpoint(
                self.state_dir,
                query,
                chunks
            )

            return {
                "answer": "All configured OpenRouter models are unavailable.",
                "checkpoint": str(checkpoint),
                "categories": categories,
                "sources": [asdict(chunk) for chunk in chunks],
                "model": None,
                "query_analysis": asdict(analysis),
                "missing_years": missing_years,
                "closest_available_years": closest_by_request,
                "retrieval": dict(self.retriever.last_retrieval_info),
            }

    def close(self) -> None:
        self.index.close()
        if self.vector_store is not None:
            self.vector_store.close()
