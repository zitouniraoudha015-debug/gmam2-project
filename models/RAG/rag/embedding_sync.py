"""Keep the vector store in step with the SQLite chunk index."""
import json
from typing import Callable, Optional

from rag.embeddings import chunk_embedding_text
from rag.vector_store import VectorRow


def sync_embeddings(
    db,
    embedder,
    store,
    batch_size: int = 64,
    progress: Optional[Callable[[int, int], None]] = None,
) -> dict:
    """Embed chunks that have no vector yet and drop vectors of removed chunks.

    Chunk ids are hashes of path, line and text, so an unchanged line keeps its
    id and is never re-embedded (no repeated API cost).
    """
    rows = db.execute(
        "SELECT c.chunk_id, c.file_path, c.category, c.text, m.reporting_years "
        "FROM chunks c LEFT JOIN chunk_metadata m ON m.chunk_id = c.chunk_id"
    ).fetchall()
    current = {row[0]: row for row in rows}
    existing = store.existing_ids()
    stale = existing - current.keys()
    missing = [chunk_id for chunk_id in current if chunk_id not in existing]
    if stale:
        store.delete_ids(stale)
    done = 0
    for start in range(0, len(missing), batch_size):
        batch_ids = missing[start:start + batch_size]
        texts = [chunk_embedding_text(current[i][3], current[i][2]) for i in batch_ids]
        vectors = embedder.embed(texts)
        store.upsert([
            VectorRow(
                chunk_id=chunk_id,
                file_path=current[chunk_id][1],
                category=current[chunk_id][2],
                reporting_years=tuple(json.loads(current[chunk_id][4] or "[]")),
                embedding=vector,
            )
            for chunk_id, vector in zip(batch_ids, vectors)
        ])
        done += len(batch_ids)
        if progress:
            progress(done, len(missing))
    return {"added": len(missing), "removed": len(stale), "total": len(current)}
