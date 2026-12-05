import hashlib
import time
from pathlib import Path


def save_checkpoint(state_dir: Path, query: str, chunks) -> Path:
    state_dir.mkdir(parents=True, exist_ok=True)
    timestamp = int(time.time())
    digest = hashlib.sha256(query.encode("utf-8")).hexdigest()[:10]
    path = state_dir / f"resume-{timestamp}-{digest}.md"
    source_lines = "\n".join(
        f"- `{chunk.file_path}` line {chunk.line_start}" for chunk in chunks
    )
    context = "\n\n".join(
        f"### {chunk.file_path}:{chunk.line_start}\n```\n{chunk.text}\n```"
        for chunk in chunks
    )
    path.write_text(
        f"# RAG resume checkpoint\n\n"
        f"## Original request\n{query}\n\n"
        f"## Sources\n{source_lines}\n\n"
        f"## Retrieved context\n{context}\n\n"
        f"## Instructions\nResume this request, verify missing facts, and continue only "
        f"after the original question is answered.\n",
        encoding="utf-8",
    )
    return path
