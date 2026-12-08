"""Vector stores: persistent ChromaDB (production) and in-memory (tests)."""
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Optional, Protocol, Sequence

from rag.corpus_paths import RAG_OUTPUT

DEFAULT_CHROMA_DIRECTORY = RAG_OUTPUT
CHROMA_ID_PAGE_SIZE = 500


@dataclass(frozen=True)
class VectorRow:
    chunk_id: str
    file_path: str
    category: str
    reporting_years: tuple[int, ...]
    embedding: Sequence[float]
    anomaly_date: Optional[str] = None
    anomaly_dates: tuple[str, ...] = ()
    anomaly_severity: str = ""
    anomaly_type: str = ""
    window_start: Optional[str] = None
    window_end: Optional[str] = None


class VectorStore(Protocol):
    def ensure_ready(self, model: str, dimensions: int, reset: bool = False) -> None: ...
    def existing_ids(self) -> set[str]: ...
    def upsert(self, rows: Sequence[VectorRow]) -> None: ...
    def delete_ids(self, ids: Iterable[str]) -> None: ...
    def search(self, query_vector: Sequence[float], limit: int,
               categories: Optional[Sequence[str]] = None,
               years: Optional[Sequence[int]] = None,
               anomaly_dates: Optional[Sequence[str]] = None,
               anomaly_severity: Optional[str] = None,
               anomaly_type: Optional[str] = None) -> list[tuple[str, float]]: ...
    def count(self) -> int: ...
    def close(self) -> None: ...


def _cosine(a: Sequence[float], b: Sequence[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


class InMemoryVectorStore:
    """Non-persistent store with the same interface (tests, small demos)."""

    def __init__(self) -> None:
        self.rows: dict[str, VectorRow] = {}
        self.model: Optional[str] = None
        self.dimensions: Optional[int] = None

    def ensure_ready(self, model: str, dimensions: int, reset: bool = False) -> None:
        if reset or (self.model, self.dimensions) not in {(None, None), (model, dimensions)}:
            self.rows.clear()
        self.model, self.dimensions = model, dimensions

    def existing_ids(self) -> set[str]:
        return set(self.rows)

    def upsert(self, rows: Sequence[VectorRow]) -> None:
        for row in rows:
            self.rows[row.chunk_id] = row

    def delete_ids(self, ids: Iterable[str]) -> None:
        for chunk_id in ids:
            self.rows.pop(chunk_id, None)

    def search(self, query_vector, limit, categories=None, years=None,
               anomaly_dates=None, anomaly_severity=None, anomaly_type=None):
        wanted_years = set(years or ())
        scored = []
        for row in self.rows.values():
            if categories and row.category not in categories:
                continue
            if wanted_years and not wanted_years.intersection(row.reporting_years):
                continue
            if anomaly_dates and not set(anomaly_dates).intersection(row.anomaly_dates):
                continue
            if anomaly_severity and row.anomaly_severity != anomaly_severity:
                continue
            if anomaly_type and row.anomaly_type != anomaly_type:
                continue
            scored.append((row.chunk_id, _cosine(query_vector, row.embedding)))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:limit]

    def count(self) -> int:
        return len(self.rows)

    def close(self) -> None:
        pass


class ChromaVectorStore:
    """Stores chunk embeddings in a local, persistent ChromaDB collection."""

    collection_name = "rag_chunk_embeddings"

    def __init__(
        self,
        persist_directory: str | Path = DEFAULT_CHROMA_DIRECTORY,
        collection_name: str = "rag_chunk_embeddings",
    ):
        try:
            import chromadb
        except ImportError as exc:
            raise RuntimeError(
                "chromadb is required for vector search: pip install chromadb"
            ) from exc
        self._chromadb = chromadb
        self.persist_directory = str(persist_directory)
        self.collection_name = collection_name
        self._client = chromadb.PersistentClient(path=str(persist_directory))
        self._collection: Optional[Any] = None

    @property
    def client(self) -> Any:
        if self._client is None:
            self._client = self._chromadb.PersistentClient(path=self.persist_directory)
        return self._client

    @property
    def collection(self) -> Any:
        if self._collection is None:
            raise RuntimeError("ChromaDB collection is not ready; call ensure_ready first")
        return self._collection

    def open_existing(self) -> tuple[str, int]:
        """Open the existing collection without creating or replacing it."""
        from chromadb.errors import NotFoundError

        try:
            collection = self.client.get_collection(
                name=self.collection_name, embedding_function=None,
            )
        except NotFoundError as exc:
            raise RuntimeError(f"Chroma collection '{self.collection_name}' was not found.") from exc
        metadata = collection.metadata or {}
        model = metadata.get("embedding_model")
        dimensions = metadata.get("embedding_dimensions")
        if not isinstance(model, str) or not model or type(dimensions) is not int or dimensions <= 0:
            raise RuntimeError("The Chroma collection is missing embedding model metadata.")
        self._collection = collection
        return model, dimensions

    def ensure_ready(self, model: str, dimensions: int, reset: bool = False) -> None:
        if dimensions <= 0:
            raise ValueError("Embedding dimensions must be positive")

        metadata: dict[str, Any] = {
            "embedding_model": model,
            "embedding_dimensions": int(dimensions),
            "hnsw:space": "cosine",
        }
        collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata=metadata,
            embedding_function=None,
        )
        stored = collection.metadata or {}
        stored_model = stored.get("embedding_model")
        stored_dimensions = stored.get("embedding_dimensions")
        if reset:
            self.client.delete_collection(name=self.collection_name)
            collection = self.client.create_collection(
                name=self.collection_name,
                metadata=metadata,
                embedding_function=None,
            )
        elif (stored_model, stored_dimensions) != (model, dimensions):
            raise RuntimeError(
                f"Stored embeddings use model '{stored_model}' ({stored_dimensions} dims) "
                f"but the current setup is '{model}' ({dimensions} dims). Re-run with "
                "--reset-vectors to rebuild the ChromaDB collection."
            )
        self._collection = collection

    def existing_ids(self) -> set[str]:
        ids = set()
        offset = 0
        while True:
            page = self.collection.get(
                limit=CHROMA_ID_PAGE_SIZE,
                offset=offset,
                include=[],
            )["ids"]
            ids.update(page)
            if len(page) < CHROMA_ID_PAGE_SIZE:
                return ids
            offset += len(page)

    def upsert(self, rows: Sequence[VectorRow]) -> None:
        if not rows:
            return
        metadatas = []
        for row in rows:
            metadata = {
                "file_path": row.file_path,
                "category": row.category,
            }
            if row.reporting_years:
                metadata["reporting_years"] = list(row.reporting_years)
            if row.anomaly_date:
                metadata["anomaly_date"] = row.anomaly_date
            if row.anomaly_dates:
                metadata["anomaly_dates"] = list(row.anomaly_dates)
            if row.anomaly_severity:
                metadata["anomaly_severity"] = row.anomaly_severity
            if row.anomaly_type:
                metadata["anomaly_type"] = row.anomaly_type
            if row.window_start:
                metadata["window_start"] = row.window_start
            if row.window_end:
                metadata["window_end"] = row.window_end
            metadatas.append(metadata)
        self.collection.upsert(
            ids=[row.chunk_id for row in rows],
            embeddings=[[float(value) for value in row.embedding] for row in rows],
            metadatas=metadatas,
        )

    def delete_ids(self, ids: Iterable[str]) -> None:
        pending = list(ids)
        for start in range(0, len(pending), 1000):
            self.collection.delete(ids=pending[start:start + 1000])

    def search(
        self,
        query_vector: Sequence[float],
        limit: int,
        categories: Optional[Sequence[str]] = None,
        years: Optional[Sequence[int]] = None,
        anomaly_dates: Optional[Sequence[str]] = None,
        anomaly_severity: Optional[str] = None,
        anomaly_type: Optional[str] = None,
    ) -> list[tuple[str, float]]:
        conditions = []
        if categories:
            conditions.append({"category": {"$in": list(categories)}})
        if years:
            year_conditions = [
                {"reporting_years": {"$contains": int(year)}} for year in years
            ]
            conditions.append(
                year_conditions[0] if len(year_conditions) == 1
                else {"$or": year_conditions}
            )
        if anomaly_dates:
            date_conditions = [
                {"anomaly_dates": {"$contains": date}} for date in anomaly_dates
            ]
            conditions.append(
                date_conditions[0] if len(date_conditions) == 1
                else {"$or": date_conditions}
            )
        if anomaly_severity:
            conditions.append({"anomaly_severity": anomaly_severity})
        if anomaly_type:
            conditions.append({"anomaly_type": anomaly_type})
        where = None
        if len(conditions) == 1:
            where = conditions[0]
        elif conditions:
            where = {"$and": conditions}

        result = self.collection.query(
            query_embeddings=[[float(value) for value in query_vector]],
            n_results=int(limit),
            where=where,
            include=["distances"],
        )
        ids = result["ids"][0]
        distances = result["distances"][0]
        return [
            (chunk_id, 1.0 - float(distance))
            for chunk_id, distance in zip(ids, distances)
        ]

    def count(self) -> int:
        return self.collection.count()

    def close(self) -> None:
        self._collection = None
        if self._client is not None:
            self._client.close()
            self._client = None
