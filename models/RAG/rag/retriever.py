import json
import math
import sqlite3
from collections import Counter
from typing import Optional

from rag.chunk import Chunk, estimate_tokens, tokenize
from rag.config import HybridWeights
from rag.episode_report import extract_episode_metadata
from rag.query_analysis import QueryAnalysis, analyze_query


class Retriever:
    def __init__(self, db: sqlite3.Connection, weights: Optional[HybridWeights] = None,
                 embedder=None, vector_store=None, vector_candidates: int = 300):
        self.db = db
        self.weights = weights or HybridWeights()
        self.embedder = embedder
        self.vector_store = vector_store
        self.vector_candidates = vector_candidates
        self.last_retrieval_info: dict = {"embeddings_used": False, "warning": None}
        self._embedding_warning: Optional[str] = None
        self.df: Counter[str] = Counter()
        self.doc_lengths: dict[str, int] = {}
        self.total_docs = 0
        self._load_stats()

    def disable_embeddings(self, warning: str) -> None:
        self.embedder = None
        self.vector_store = None
        self._embedding_warning = warning

    def _load_stats(self) -> None:
        rows = self.db.execute(
            "SELECT chunk_id, term_json, length FROM chunks"
        ).fetchall()
        self.df = Counter()
        self.doc_lengths = {}
        for chunk_id, term_json, length in rows:
            counts = json.loads(term_json)
            self.doc_lengths[chunk_id] = length
            self.df.update(counts.keys())
        self.total_docs = len(rows)

    @staticmethod
    def route_categories(query: str) -> list[str]:
        query_lower = query.lower()
        code_signals = ("class ", "def ", "function ", "import ", "error", "bug",
                        "api", "code", "method", "test")
        data_signals = ("csv", "data", "dataset", "year", "value", "statistics",
                        "compare", "average", "total", "tunis", "electric")
        docs_signals = ("documentation", "readme", "guide", "how", "explain")
        if any(signal in query_lower for signal in code_signals):
            return ["code", "tests", "documentation"]
        if any(signal in query_lower for signal in data_signals):
            return ["data", "documentation"]
        if any(signal in query_lower for signal in docs_signals):
            return ["documentation", "code"]
        return ["code", "data", "documentation", "tests"]

    def _keyword_scores(self, query: str, chunks: list[Chunk]) -> dict[str, float]:
        query_terms = set(tokenize(query))
        if not query_terms:
            return {chunk.chunk_id: 0.0 for chunk in chunks}
        average_length = (
            sum(self.doc_lengths.values()) / len(self.doc_lengths)
            if self.doc_lengths else 1.0
        )
        scores = {}
        for chunk in chunks:
            row = self.db.execute(
                "SELECT term_json, length FROM chunks WHERE chunk_id = ?",
                (chunk.chunk_id,),
            ).fetchone()
            if not row:
                scores[chunk.chunk_id] = 0.0
                continue
            counts = json.loads(row[0])
            length = row[1]
            score = 0.0
            for term in query_terms:
                frequency = counts.get(term, 0)
                if not frequency:
                    continue
                df = self.df.get(term, 0)
                idf = math.log(1 + (self.total_docs - df + 0.5) / (df + 0.5))
                normalization = 1.2 * (0.25 + 0.75 * length / average_length)
                score += idf * frequency * 2.2 / (frequency + normalization)
            scores[chunk.chunk_id] = score
        maximum = max(scores.values(), default=0.0)
        if maximum <= 0:
            return {chunk_id: 0.0 for chunk_id in scores}
        return {chunk_id: score / maximum for chunk_id, score in scores.items()}

    def _semantic_scores(self, query: str, chunks: list[Chunk]) -> dict[str, float]:
        if not chunks:
            return {}
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.metrics.pairwise import cosine_similarity
        except ImportError:
            return self._keyword_scores(query, chunks)

        texts = [chunk.text for chunk in chunks]
        vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_features=5000,
        )
        matrix = vectorizer.fit_transform([query] + texts)
        similarities = cosine_similarity(matrix[0:1], matrix[1:]).ravel()
        return {
            chunk.chunk_id: float(max(0.0, min(1.0, score)))
            for chunk, score in zip(chunks, similarities)
        }

    def _metadata_scores(
        self,
        analysis: QueryAnalysis,
        chunks: list[Chunk],
    ) -> dict[str, float]:
        scores = {}
        for chunk in chunks:
            score = 0.0
            if analysis.years:
                requested = set(analysis.years)
                reporting = set(chunk.reporting_years)
                overlap = requested.intersection(reporting)
                if overlap:
                    score += 0.70 * len(overlap) / len(requested)
                    exact_period_match = len(reporting) == 1 and overlap == requested
                    if exact_period_match:
                        score += 0.20
            if analysis.entities:
                chunk_entities = {value.strip().lower() for value in chunk.entity.split(",")}
                overlap = {
                    entity.lower() for entity in analysis.entities
                }.intersection(chunk_entities)
                if overlap:
                    score += 0.30 * len(overlap) / len(analysis.entities)
            if chunk.category in analysis.categories:
                score += 0.10
            scores[chunk.chunk_id] = min(1.0, score)
        return scores

    def _embedding_scores(
        self,
        query: str,
        candidates: list[Chunk],
        categories: list[str],
        analysis: QueryAnalysis,
    ) -> Optional[dict[str, float]]:
        """Vector-similarity scores in [0, 1], or None when unavailable."""
        if (self.embedder is None or self.vector_store is None
                or not candidates or self.weights.embedding <= 0):
            return None
        try:
            query_vector = self.embedder.embed([query.strip() or " "])[0]
            hits = self.vector_store.search(
                query_vector,
                limit=self.vector_candidates,
                categories=categories or None,
                years=list(analysis.years) or None,
                anomaly_dates=list(analysis.anomaly_dates) or None,
                anomaly_severity=analysis.anomaly_severity or None,
                anomaly_type=analysis.anomaly_type or None,
            )
        except Exception as exc:  # network / database problem: degrade gracefully
            self.last_retrieval_info["warning"] = (
                f"Embeddings unavailable, lexical search used: {exc}"
            )
            return None
        wanted = {chunk.chunk_id for chunk in candidates}
        similarities = {
            chunk_id: max(0.0, similarity)
            for chunk_id, similarity in hits if chunk_id in wanted
        }
        maximum = max(similarities.values(), default=0.0)
        if maximum <= 0:
            self.last_retrieval_info["warning"] = (
                "No stored embeddings matched the candidates; run the embedding "
                "sync. Lexical search used."
            )
            return None
        return {chunk_id: score / maximum for chunk_id, score in similarities.items()}

    def available_years(self) -> tuple[int, ...]:
        rows = self.db.execute(
            "SELECT DISTINCT reporting_year FROM chunk_reporting_year "
            "ORDER BY reporting_year"
        ).fetchall()
        return tuple(row[0] for row in rows)

    def closest_available_year(self, requested_year: int) -> Optional[int]:
        available = self.available_years()
        if not available:
            return None
        return min(available, key=lambda year: (abs(year - requested_year), year))

    def retrieve(self, query: str, top_k: int = 8,
                 categories: Optional[list[str]] = None,
                 token_limit: Optional[int] = None) -> list[Chunk]:
        self._load_stats()
        self.last_retrieval_info = {
            "embeddings_used": False,
            "warning": self._embedding_warning,
        }
        analysis = analyze_query(query)
        categories = categories or list(analysis.categories)
        placeholders = ",".join("?" for _ in categories)
        joins = ""
        where_year = ""
        parameters = []
        if analysis.years:
            year_placeholders = ",".join("?" for _ in analysis.years)
            joins += """
            JOIN (
                SELECT DISTINCT chunk_id
                FROM chunk_reporting_year
                WHERE reporting_year IN (PLACEHOLDERS)
            ) y ON y.chunk_id = c.chunk_id
            """.replace("PLACEHOLDERS", year_placeholders)
            parameters.extend(analysis.years)
        parameters.extend(categories)
        rows = self.db.execute(
            f"""
            SELECT c.chunk_id, c.file_path, c.category, c.line_start,
                   c.line_end, c.text, c.term_json, c.length,
                   m.document_id, m.document_name, m.reporting_years,
                   m.publication_year, m.entities, m.page_number, m.source
            FROM chunks c
            LEFT JOIN chunk_metadata m ON m.chunk_id = c.chunk_id
            {joins}
            WHERE c.category IN ({placeholders})
            """,
            parameters,
        ).fetchall()

        candidates = []
        for row in rows:
            (chunk_id, file_path, category, line_start, line_end, text,
             term_json, length, document_id, document_name,
             reporting_json, publication_year, entities_json,
             page_number, source) = row
            candidates.append(Chunk(
                chunk_id=chunk_id,
                file_path=file_path,
                category=category,
                line_start=line_start,
                line_end=line_end,
                text=text,
                document_id=document_id or "",
                document_name=document_name or file_path,
                reporting_years=tuple(json.loads(reporting_json or "[]")),
                publication_year=publication_year,
                entity=", ".join(json.loads(entities_json or "[]")),
                page_number=page_number,
                source=source or file_path,
            ))

        if analysis.anomaly_dates or analysis.anomaly_severity or analysis.anomaly_type:
            requested_dates = set(analysis.anomaly_dates)
            filtered_candidates = []
            for chunk in candidates:
                metadata = extract_episode_metadata(chunk.text)
                if metadata is None:
                    continue
                if requested_dates and not requested_dates.intersection(
                    metadata.anomaly_dates
                ):
                    continue
                if (analysis.anomaly_severity
                        and metadata.anomaly_severity != analysis.anomaly_severity):
                    continue
                if analysis.anomaly_type and metadata.anomaly_type != analysis.anomaly_type:
                    continue
                filtered_candidates.append(chunk)
            candidates = filtered_candidates

        if analysis.years:
            requested = set(analysis.years)
            year_matches = [
                chunk for chunk in candidates
                if set(chunk.reporting_years).intersection(requested)
            ]
            candidates = year_matches

        keyword_scores = self._keyword_scores(query, candidates)
        semantic_scores = self._semantic_scores(query, candidates)
        metadata_scores = self._metadata_scores(analysis, candidates)

        embedding_scores = self._embedding_scores(
            query, candidates, categories, analysis
        )
        embedding_share = self.weights.embedding if embedding_scores is not None else 0.0
        self.last_retrieval_info["embeddings_used"] = embedding_scores is not None

        scored = []
        for chunk in candidates:
            lexical_score = (
                self.weights.semantic * semantic_scores.get(chunk.chunk_id, 0.0)
                + self.weights.keyword * keyword_scores.get(chunk.chunk_id, 0.0)
                + self.weights.metadata * metadata_scores.get(chunk.chunk_id, 0.0)
            )
            final_score = (1.0 - embedding_share) * lexical_score
            if embedding_scores is not None:
                final_score += embedding_share * embedding_scores.get(chunk.chunk_id, 0.0)
            scored.append((final_score, chunk))

        scored.sort(key=lambda item: item[0], reverse=True)
        result = []
        used_tokens = 0
        for _, chunk in scored[:top_k * 4]:
            chunk_tokens = estimate_tokens(chunk.text)
            if token_limit is not None and used_tokens + chunk_tokens > token_limit:
                continue
            result.append(chunk)
            used_tokens += chunk_tokens
            if len(result) >= top_k:
                break
        return result
