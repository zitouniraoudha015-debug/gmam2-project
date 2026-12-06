"""Vector stores: PostgreSQL + pgvector (production) and in-memory (tests)."""
import math
import os
import re
from dataclasses import dataclass
from typing import Iterable, Optional, Protocol, Sequence

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,62}$")
HNSW_MAX_DIMENSIONS = 2000


@dataclass(frozen=True)
class VectorRow:
    chunk_id: str
    file_path: str
    category: str
    reporting_years: tuple[int, ...]
    embedding: Sequence[float]


class VectorStore(Protocol):
    def ensure_ready(self, model: str, dimensions: int, reset: bool = False) -> None: ...
    def existing_ids(self) -> set[str]: ...
    def upsert(self, rows: Sequence[VectorRow]) -> None: ...
    def delete_ids(self, ids: Iterable[str]) -> None: ...
    def search(self, query_vector: Sequence[float], limit: int,
               categories: Optional[Sequence[str]] = None,
               years: Optional[Sequence[int]] = None) -> list[tuple[str, float]]: ...
    def count(self) -> int: ...
    def close(self) -> None: ...


def database_url_from_env() -> Optional[str]:
    return os.getenv("DATABASE_URL") or os.getenv("PGVECTOR_URL") or None


def _vector_literal(vector: Sequence[float]) -> str:
    return "[" + ",".join(f"{float(value):.7g}" for value in vector) + "]"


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

    def search(self, query_vector, limit, categories=None, years=None):
        wanted_years = set(years or ())
        scored = []
        for row in self.rows.values():
            if categories and row.category not in categories:
                continue
            if wanted_years and not wanted_years.intersection(row.reporting_years):
                continue
            scored.append((row.chunk_id, _cosine(query_vector, row.embedding)))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:limit]

    def count(self) -> int:
        return len(self.rows)

    def close(self) -> None:
        pass


class PgVectorStore:
    """Stores chunk embeddings in PostgreSQL with the pgvector extension.

    * cosine distance (``<=>``) with an HNSW index for unfiltered search;
    * when a year/category filter is present the search is exact (index scan
      disabled for that query) so the filter never hides true neighbours;
    * a small metadata table records the embedding model and dimension so a
      mismatch is detected instead of silently mixing incompatible vectors.
    """

    def __init__(self, dsn: Optional[str] = None, table: str = "rag_chunk_embeddings",
                 meta_table: str = "rag_embedding_meta"):
        self.dsn = dsn or database_url_from_env()
        if not self.dsn:
            raise RuntimeError(
                "No PostgreSQL connection string. Set DATABASE_URL in .env, e.g. "
                "postgresql://rag:rag@localhost:5432/ragdb"
            )
        for name in (table, meta_table):
            if not _IDENTIFIER.match(name):
                raise ValueError(f"Invalid table name: {name!r}")
        self.table = table
        self.meta_table = meta_table
        self._conn = None
        self.dimensions: Optional[int] = None

    @property
    def conn(self):
        if self._conn is None:
            try:
                import psycopg
            except ImportError as exc:
                raise RuntimeError(
                    "psycopg is required for pgvector: pip install \"psycopg[binary]\""
                ) from exc
            try:
                self._conn = psycopg.connect(self.dsn, autocommit=True)
            except Exception as exc:
                raise RuntimeError(
                    f"Cannot connect to PostgreSQL ({exc.__class__.__name__}): {exc}"
                ) from exc
        return self._conn

    def _sql(self):
        from psycopg import sql
        return sql

    def ensure_ready(self, model: str, dimensions: int, reset: bool = False) -> None:
        sql = self._sql()
        table = sql.Identifier(self.table)
        meta = sql.Identifier(self.meta_table)
        try:
            self.conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        except Exception as exc:
            raise RuntimeError(
                "Could not enable the pgvector extension (needs a superuser once, "
                f"or use the pgvector Docker image): {exc}"
            ) from exc
        self.conn.execute(sql.SQL(
            "CREATE TABLE IF NOT EXISTS {} (id integer PRIMARY KEY, "
            "model text NOT NULL, dimensions integer NOT NULL)").format(meta))
        row = self.conn.execute(sql.SQL(
            "SELECT model, dimensions FROM {} WHERE id = 1").format(meta)).fetchone()
        if row and (row[0], row[1]) != (model, dimensions):
            if not reset:
                raise RuntimeError(
                    f"Stored embeddings use model '{row[0]}' ({row[1]} dims) but the "
                    f"current setup is '{model}' ({dimensions} dims). Re-run with "
                    "--reset-vectors to rebuild the vector table."
                )
        if reset:
            self.conn.execute(sql.SQL("DROP TABLE IF EXISTS {}").format(table))
            self.conn.execute(sql.SQL("DELETE FROM {}").format(meta))
        self.conn.execute(sql.SQL(
            "CREATE TABLE IF NOT EXISTS {} ("
            "chunk_id text PRIMARY KEY, file_path text NOT NULL, "
            "category text NOT NULL, "
            "reporting_years integer[] NOT NULL DEFAULT '{{}}', "
            "embedding vector({}) NOT NULL)").format(table, sql.SQL(str(int(dimensions)))))
        self.conn.execute(sql.SQL(
            "INSERT INTO {} (id, model, dimensions) VALUES (1, %s, %s) "
            "ON CONFLICT (id) DO UPDATE SET model = EXCLUDED.model, "
            "dimensions = EXCLUDED.dimensions").format(meta), (model, dimensions))
        self.conn.execute(sql.SQL(
            "CREATE INDEX IF NOT EXISTS {} ON {} (category)").format(
            sql.Identifier(f"{self.table}_category_idx"), table))
        self.conn.execute(sql.SQL(
            "CREATE INDEX IF NOT EXISTS {} ON {} USING gin (reporting_years)").format(
            sql.Identifier(f"{self.table}_years_idx"), table))
        if dimensions <= HNSW_MAX_DIMENSIONS:
            self.conn.execute(sql.SQL(
                "CREATE INDEX IF NOT EXISTS {} ON {} "
                "USING hnsw (embedding vector_cosine_ops)").format(
                sql.Identifier(f"{self.table}_hnsw_idx"), table))
        self.dimensions = dimensions

    def existing_ids(self) -> set[str]:
        sql = self._sql()
        rows = self.conn.execute(
            sql.SQL("SELECT chunk_id FROM {}").format(sql.Identifier(self.table))).fetchall()
        return {row[0] for row in rows}

    def upsert(self, rows: Sequence[VectorRow]) -> None:
        if not rows:
            return
        sql = self._sql()
        query = sql.SQL(
            "INSERT INTO {} (chunk_id, file_path, category, reporting_years, embedding) "
            "VALUES (%s, %s, %s, %s, %s::vector) "
            "ON CONFLICT (chunk_id) DO UPDATE SET file_path = EXCLUDED.file_path, "
            "category = EXCLUDED.category, reporting_years = EXCLUDED.reporting_years, "
            "embedding = EXCLUDED.embedding").format(sql.Identifier(self.table))
        data = [
            (row.chunk_id, row.file_path, row.category, list(row.reporting_years),
             _vector_literal(row.embedding))
            for row in rows
        ]
        with self.conn.cursor() as cursor:
            cursor.executemany(query, data)

    def delete_ids(self, ids: Iterable[str]) -> None:
        sql = self._sql()
        pending = list(ids)
        query = sql.SQL("DELETE FROM {} WHERE chunk_id = ANY(%s)").format(
            sql.Identifier(self.table))
        for start in range(0, len(pending), 1000):
            self.conn.execute(query, (pending[start:start + 1000],))

    def search(self, query_vector, limit, categories=None, years=None):
        sql = self._sql()
        conditions = []
        params: list = [_vector_literal(query_vector)]
        if categories:
            conditions.append(sql.SQL("category = ANY(%s)"))
            params.append(list(categories))
        if years:
            conditions.append(sql.SQL("reporting_years && %s::integer[]"))
            params.append([int(year) for year in years])
        where = sql.SQL(" WHERE ") + sql.SQL(" AND ").join(conditions) if conditions else sql.SQL("")
        query = sql.SQL(
            "SELECT chunk_id, 1 - (embedding <=> %s::vector) AS similarity FROM {}{} "
            "ORDER BY embedding <=> %s::vector LIMIT %s"
        ).format(sql.Identifier(self.table), where)
        params = [params[0]] + params[1:] + [params[0], int(limit)]
        with self.conn.transaction():
            if conditions:
                # Exact search under a filter: the HNSW index only post-filters.
                self.conn.execute("SET LOCAL enable_indexscan = off")
            else:
                self.conn.execute("SET LOCAL hnsw.ef_search = %s" % max(40, min(1000, int(limit))))
            rows = self.conn.execute(query, params).fetchall()
        return [(row[0], float(row[1])) for row in rows]

    def count(self) -> int:
        sql = self._sql()
        return self.conn.execute(
            sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(self.table))
        ).fetchone()[0]

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
