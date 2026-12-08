import hashlib
import json
import sqlite3
import csv
import io
import re
from collections import Counter
from pathlib import Path
from typing import Iterable, Optional

from rag.chunk import tokenize
from rag.corpus_paths import DOCUMENT_ROOT, EPISODE_REPORT, document_paths, runtime_directory
from rag.query_analysis import (
    extract_entities,
    extract_publication_year,
    extract_record_reporting_years,
)
from rag.episode_report import extract_episode_metadata, iter_episode_chunks


SUPPORTED_TEXT_EXTENSIONS = {
    ".txt", ".md", ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".cpp",
    ".c", ".h", ".hpp", ".cs", ".go", ".rs", ".php", ".rb", ".json",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".csv", ".xlsx", ".sql",
    ".html", ".css", ".xml", ".sh",
}


class RAGIndex:
    def __init__(
        self,
        root: Path,
        db_path: Optional[Path] = None,
        source_file: Optional[Path] = None,
        additional_files: Optional[Iterable[Path]] = None,
        *,
        read_only: bool = False,
    ):
        self.root = root.resolve()
        self.source_file = source_file.resolve() if source_file else None
        self.output_dir = runtime_directory(self.root, self.source_file)
        self.db_path = (db_path or self.output_dir / ".rag_index.sqlite").resolve()
        self._additional_sources: dict[str, str] = {}
        if read_only:
            if self.source_file is not None or additional_files is not None:
                raise ValueError("A read-only index cannot register or override source files.")
            self.db = sqlite3.connect(self.db_path.as_uri() + "?mode=ro", uri=True)
            return

        extra_sources = list(additional_files or ())
        if self.source_file is None and self.root == DOCUMENT_ROOT:
            if not EPISODE_REPORT.is_file():
                raise FileNotFoundError(f"M2 diagnostic report does not exist: {EPISODE_REPORT}")
            extra_sources.insert(0, EPISODE_REPORT)
        if self.source_file:
            if not self.source_file.is_file():
                raise FileNotFoundError(f"Source file does not exist: {self.source_file}")
            try:
                self.source_file.relative_to(self.root)
            except ValueError as exc:
                raise ValueError("Source file must be inside the index root") from exc
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.db_path)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                chunk_id TEXT PRIMARY KEY,
                file_path TEXT NOT NULL,
                category TEXT NOT NULL,
                line_start INTEGER NOT NULL,
                line_end INTEGER NOT NULL,
                text TEXT NOT NULL,
                term_json TEXT NOT NULL,
                length INTEGER NOT NULL,
                source_mtime REAL NOT NULL
            )
        """)
        self.db.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS chunk_fts
            USING fts5(chunk_id UNINDEXED, text)
        """)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS chunk_metadata (
                chunk_id TEXT PRIMARY KEY,
                document_id TEXT NOT NULL,
                document_name TEXT NOT NULL,
                reporting_years TEXT NOT NULL,
                publication_year INTEGER,
                category TEXT NOT NULL,
                entities TEXT NOT NULL,
                page_number INTEGER,
                source TEXT NOT NULL
            )
        """)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS chunk_reporting_year (
                chunk_id TEXT NOT NULL,
                reporting_year INTEGER NOT NULL,
                PRIMARY KEY (chunk_id, reporting_year)
            )
        """)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS chunk_entity (
                chunk_id TEXT NOT NULL,
                entity TEXT NOT NULL,
                PRIMARY KEY (chunk_id, entity)
            )
        """)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS index_sources (
                source_path TEXT PRIMARY KEY,
                relative_path TEXT NOT NULL UNIQUE
            )
        """)
        for path in extra_sources:
            self._register_additional_file(path)
        self._load_additional_sources()
        self.db.execute(
            "CREATE INDEX IF NOT EXISTS idx_chunk_metadata_category "
            "ON chunk_metadata(category)"
        )
        self.db.execute(
            "CREATE INDEX IF NOT EXISTS idx_reporting_year "
            "ON chunk_reporting_year(reporting_year)"
        )
        self.db.execute(
            "CREATE INDEX IF NOT EXISTS idx_chunk_entity "
            "ON chunk_entity(entity)"
        )
        self.db.execute(
            "CREATE INDEX IF NOT EXISTS idx_chunk_metadata_document "
            "ON chunk_metadata(document_id)"
        )

    @staticmethod
    def classify(path: Path) -> str:
        relative = path.as_posix().lower()
        suffix = path.suffix.lower()
        if "/test" in relative or "test_" in path.name.lower() or "_test" in path.name.lower():
            return "tests"
        if suffix in {".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".cpp",
                      ".c", ".h", ".hpp", ".cs", ".go", ".rs", ".php", ".rb"}:
            return "code"
        if suffix in {".csv", ".xlsx", ".xls", ".sav"}:
            return "data"
        if suffix in {".md", ".txt", ".rst"}:
            return "documentation"
        if suffix in {".png", ".jpg", ".jpeg", ".pdf", ".docx"}:
            return "binary_document"
        return "other"

    @staticmethod
    def iter_source_lines(path: Path) -> Iterable[tuple[int, str]]:
        if path.suffix.lower() == ".csv":
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                text = path.read_text(encoding="utf-8", errors="replace")
            rows = list(csv.reader(io.StringIO(text)))
            if not rows:
                return
            headers = [header.strip() or f"column_{index + 1}"
                       for index, header in enumerate(rows[0])]
            for line_number, values in enumerate(rows[1:], start=2):
                if not any(value.strip() for value in values):
                    continue
                pairs = [
                    f"{header}={values[index].strip()}"
                    for index, header in enumerate(headers)
                    if index < len(values) and values[index].strip()
                ]
                yield line_number, " | ".join(pairs)
            return
        if path.suffix.lower() == ".xlsx":
            try:
                import openpyxl
            except ImportError as exc:
                raise RuntimeError("openpyxl is required to index .xlsx files") from exc
            workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
            line_number = 1
            try:
                for sheet in workbook.worksheets:
                    rows = sheet.iter_rows(values_only=True)
                    first = next(rows, None)
                    headers = [
                        str(value).strip() if value is not None else f"column_{index + 1}"
                        for index, value in enumerate(first or ())
                    ]
                    for row in rows:
                        values = [" " if value is None else str(value) for value in row]
                        pairs = [
                            f"{headers[index]}={value.strip()}"
                            for index, value in enumerate(values)
                            if index < len(headers) and value.strip()
                        ]
                        yield line_number, f"Sheet={sheet.title} | " + " | ".join(pairs)
                        line_number += 1
            finally:
                workbook.close()
            return
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = path.read_text(encoding="utf-8", errors="replace")
        for index, line in enumerate(text.splitlines(), start=1):
            yield index, line

    def _source_paths(self) -> Iterable[Path]:
        if self.source_file:
            if self.source_file.suffix.lower() not in SUPPORTED_TEXT_EXTENSIONS:
                raise ValueError(f"Unsupported source file type: {self.source_file.suffix}")
            yield self.source_file
            return
        root_paths = []
        for path in sorted(document_paths(self.root)):
            if not path.is_file() or path.suffix.lower() not in SUPPORTED_TEXT_EXTENSIONS:
                continue
            if any(part.startswith(".") for part in path.relative_to(self.root).parts):
                continue
            root_paths.append(path.resolve())
            yield path
        for source_path in sorted(self._additional_sources):
            path = Path(source_path)
            if path in root_paths:
                continue
            if not path.is_file():
                raise FileNotFoundError(
                    f"Registered additional source does not exist: {path}"
                )
            if path.suffix.lower() not in SUPPORTED_TEXT_EXTENSIONS:
                raise ValueError(f"Unsupported source file type: {path.suffix}")
            yield path

    def _register_additional_file(self, path: Path) -> None:
        source = path.resolve()
        if not source.is_file():
            raise FileNotFoundError(f"Additional source file does not exist: {source}")
        if source.suffix.lower() not in SUPPORTED_TEXT_EXTENSIONS:
            raise ValueError(f"Unsupported source file type: {source.suffix}")
        try:
            source.relative_to(self.root)
            return
        except ValueError:
            relative = source.name

        root_source = self.root / relative
        if root_source.is_file() and root_source.resolve() != source:
            raise ValueError(
                f"Additional source name conflicts with an indexed file: {relative}"
            )
        existing = self.db.execute(
            "SELECT source_path FROM index_sources WHERE relative_path = ?",
            (relative,),
        ).fetchone()
        if existing and Path(existing[0]).resolve() != source:
            raise ValueError(
                f"Additional source name is already registered: {relative}"
            )
        self.db.execute(
            "INSERT OR IGNORE INTO index_sources (source_path, relative_path) "
            "VALUES (?, ?)",
            (str(source), relative),
        )

    def _load_additional_sources(self) -> None:
        rows = self.db.execute(
            "SELECT source_path, relative_path FROM index_sources"
        ).fetchall()
        self._additional_sources = {
            str(Path(source_path).resolve()): relative
            for source_path, relative in rows
        }

    def _relative_path(self, path: Path) -> str:
        resolved = path.resolve()
        try:
            return resolved.relative_to(self.root).as_posix()
        except ValueError:
            relative = self._additional_sources.get(str(resolved))
            if relative is None:
                raise ValueError(
                    f"Source file is not registered in this index: {resolved}"
                )
            return relative

    def chunk_counts(self) -> tuple[int, int]:
        """Return total chunks and diagnostic report chunks."""
        total, report = self.db.execute(
            "SELECT COUNT(*), COUNT(CASE WHEN m.document_name = ? THEN 1 END) "
            "FROM chunks c LEFT JOIN chunk_metadata m ON m.chunk_id = c.chunk_id",
            (EPISODE_REPORT.name,),
        ).fetchone()
        return total, report

    def rebuild(self) -> int:
        self.db.execute("DELETE FROM chunks")
        self.db.execute("DELETE FROM chunk_fts")
        self.db.execute("DELETE FROM chunk_metadata")
        self.db.execute("DELETE FROM chunk_reporting_year")
        self.db.execute("DELETE FROM chunk_entity")
        indexed = 0
        for path in self._source_paths():
            indexed += self._index_path(path)
        self.db.commit()
        return indexed

    def incremental_rebuild(self) -> int:
        indexed = 0
        for path in self._source_paths():
            relative = self._relative_path(path)
            mtime = path.stat().st_mtime
            existing = self.db.execute(
                "SELECT 1 FROM chunks WHERE file_path = ? AND source_mtime = ? LIMIT 1",
                (relative, mtime),
            ).fetchone()
            if existing:
                continue
            old_ids = self.db.execute(
                "SELECT chunk_id FROM chunks WHERE file_path = ?", (relative,)
            ).fetchall()
            for (old_id,) in old_ids:
                self.db.execute("DELETE FROM chunk_fts WHERE chunk_id = ?", (old_id,))
                self.db.execute("DELETE FROM chunk_metadata WHERE chunk_id = ?", (old_id,))
                self.db.execute("DELETE FROM chunk_reporting_year WHERE chunk_id = ?", (old_id,))
                self.db.execute("DELETE FROM chunk_entity WHERE chunk_id = ?", (old_id,))
            self.db.execute("DELETE FROM chunks WHERE file_path = ?", (relative,))
            indexed += self._index_path(path)
        self.db.commit()
        return indexed

    def _index_path(self, path: Path) -> int:
        relative = self._relative_path(path)
        category = self.classify(path)
        mtime = path.stat().st_mtime
        document_id = hashlib.sha256(relative.encode("utf-8")).hexdigest()
        indexed = 0
        source_lines = (
            iter_episode_chunks(path)
            if path.name == "episode_influence_report.md"
            else self.iter_source_lines(path)
        )
        for line_number, line in source_lines:
            if not line.strip():
                continue
            raw = f"{relative}:{line_number}\n{line}"
            chunk_id = hashlib.sha256(raw.encode("utf-8")).hexdigest()
            term_counts = Counter(tokenize(raw))
            episode_metadata = extract_episode_metadata(line)
            reporting_years = (
                episode_metadata.reporting_years if episode_metadata
                else extract_record_reporting_years(line)
            )
            entities = extract_entities(raw)
            publication_year = extract_publication_year(
                f"{path.name} {line}"
            )
            self.db.execute(
                "INSERT OR REPLACE INTO chunks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (chunk_id, relative, category, line_number, line_number,
                 raw, json.dumps(dict(term_counts)), sum(term_counts.values()), mtime),
            )
            self.db.execute("INSERT INTO chunk_fts VALUES (?, ?)", (chunk_id, raw))
            self.db.execute(
                """
                INSERT OR REPLACE INTO chunk_metadata
                (chunk_id, document_id, document_name, reporting_years,
                 publication_year, category, entities, page_number, source)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    chunk_id,
                    document_id,
                    path.name,
                    json.dumps(reporting_years),
                    publication_year,
                    category,
                    json.dumps(entities),
                    line_number if category == "binary_document" else None,
                    str(path.resolve()),
                ),
            )
            for reporting_year in reporting_years:
                self.db.execute(
                    """
                    INSERT OR REPLACE INTO chunk_reporting_year
                    (chunk_id, reporting_year) VALUES (?, ?)
                    """,
                    (chunk_id, reporting_year),
                )
            for entity in entities:
                self.db.execute(
                    """
                    INSERT OR REPLACE INTO chunk_entity
                    (chunk_id, entity) VALUES (?, ?)
                    """,
                    (chunk_id, entity),
                )
            indexed += 1
        return indexed

    def close(self) -> None:
        self.db.close()
