# RAG: line-level hybrid retrieval with ChromaDB

A local Retrieval-Augmented Generation system. Files (CSV, XLSX, text, code) are split into one chunk per line and indexed in SQLite before queries are run. Chunks are also embedded in a persistent local ChromaDB collection and retrieval uses a hybrid score. Answers are written by an OpenRouter model (`openai/gpt-4o-mini` by default) and cite file and line.

One OpenRouter API key is used for both the chat model and the embeddings.

## Architecture

```
INDEXING (before queries; repeat after source changes)
CSV / XLSX / text / code -> one-line chunks + metadata -> SQLite index
                                                     \-> optional embeddings -> ChromaDB

QUERY (for each user question)
user question -> analyze years/entities/intent + route category
              -> filter indexed SQLite chunks by category and requested year
              -> score lexical matches: TF-IDF, BM25, metadata
              -> optionally score embedding similarity and combine scores
              -> rank chunks -> select top-k within token budget
              -> OpenRouter chat model -> answer with citations
```

**Default weights**

* The lexical score is `0.55 × TF-IDF + 0.25 × BM25 + 0.20 × metadata`. These three weights are normalized within the lexical score.
* When embeddings are available, the final score is `0.65 × lexical score + 0.35 × embedding similarity` (`--embedding-weight` defaults to `0.35`).
* Without synced vectors or a working embedding service, the system uses the lexical score alone. Embeddings are optional; they do not replace the SQLite index or the lexical search.

* **SQLite** (`.rag_index.sqlite` inside `--root`) holds the indexed chunks, FTS5 index and metadata.
* **ChromaDB** (`.chroma` in this project folder) holds one persistent embedding per chunk and searches with cosine distance.
* **Embeddings** come from OpenRouter (`openai/text-embedding-3-small`, 1536 dimensions).
* If embedding setup or sync fails, the CLI reports the error and continues with lexical retrieval; the answer's `retrieval.warning` contains the reason. Query-time embedding failures also fall back to lexical retrieval and report a warning.
* The strict year filter is applied before final ranking: embeddings cannot return a line outside a requested year.

## Setup

Requires Python 3.10+. ChromaDB stores vectors locally; no PostgreSQL server is required.

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env                                    # then edit it
```

`.env`:

```env
OPENROUTER_API_KEY=sk-or-...
```

## Usage

Run all commands from this folder.

```bash
# 1. Index the data and embed every chunk (first run takes a few minutes)
python -m rag --root dataset_clean --rebuild

# 2. Ask a question
python -m rag --root dataset_clean --query "What was electricity production in 2022?"
```

On later runs only new or changed lines are indexed and embedded; unchanged lines keep their vectors, so no embedding cost is repeated.

To index one episode report without the other files in its directory:

```bash
python -m rag --root <report-directory> --only-file episode_influence_report.md \
  --collection-name episode_influence_report --rebuild
```

To add an external report to the existing dataset index, use `--add-file` with
the dataset root. Its chunks are stored in that root's SQLite index and its
embeddings are synchronized to the same Chroma collection; the source is
remembered for later incremental runs and rebuilds. Do not combine this with
`--only-file`.

```bash
python -m rag --root dataset_clean \
  --add-file "<path-to-report>/episode_influence_report.md" \
  --collection-name rag_chunk_embeddings
```

### Options

| Option | Default | Description |
|---|---|---|
| `--root` | `.` | Directory to index |
| `--only-file` | none | Restrict indexing to one file inside `--root` |
| `--add-file` | none | Persistently add an external file alongside `--root`; repeat to add multiple files |
| `--rebuild` | off | Rebuild the SQLite index (existing vectors are reused) |
| `--query` | none | Ask one question and exit |
| `--top-k` | 8 | Number of lines sent to the model |
| `--models` | `openai/gpt-4o-mini` | Comma-separated chat models, tried in order |
| `--semantic-weight` / `--keyword-weight` / `--metadata-weight` | 0.55 / 0.25 / 0.20 | Weights inside the lexical score |
| `--embedding-weight` | 0.35 | Share (0 to 1) of the final score from vector similarity. `0` disables embedding setup and syncing |
| `--vector-store` | `auto` | `auto` (persistent local ChromaDB), `chroma`, `memory`, `none` |
| `--collection-name` | `rag_chunk_embeddings` | ChromaDB collection for this index |
| `--embedder` | `openrouter` | `openrouter`, or `hashing` (offline, not semantic, for tests) |
| `--embedding-model` | `openai/text-embedding-3-small` | OpenRouter embedding model |
| `--embedding-dimensions` | 1536 | Vector size; must match the model |
| `--skip-embedding-sync` | off | Do not embed new lines on this run |
| `--reset-vectors` | off | Recreate the ChromaDB collection |

**Changing the embedding model or dimensions** requires `--reset-vectors`; otherwise the program stops with a clear message instead of mixing incompatible vectors.

### Cost

The bundled `dataset_clean` produces about 46,600 chunks, roughly 3.4 million tokens by the project's own estimate (the embedded text is a little shorter, since file paths are dropped). At OpenRouter's listed price of $0.02 per million tokens for `text-embedding-3-small`, embedding everything costs well under $0.10, once. Each question then embeds only the question text.

### Library use

```python
from pathlib import Path
from rag import RAGAssistant, OpenRouterEmbedder, ChromaVectorStore

store = ChromaVectorStore()
embedder = OpenRouterEmbedder()
store.ensure_ready(embedder.name, embedder.dimensions)

assistant = RAGAssistant(Path("dataset_clean").resolve(),
                         embedder=embedder, vector_store=store)
assistant.index.incremental_rebuild()
assistant.sync_embeddings()
# assistant.ask("...", router)   # router: rag.providers.OpenRouterRouter
assistant.close()
```

## Project structure

```
RAG/
├── rag/
│   ├── cli.py              Command-line interface
│   ├── assistant.py        Orchestration: index, embeddings sync, retrieve, generate
│   ├── indexer.py          SQLite + FTS5 index, CSV/XLSX/text readers
│   ├── embeddings.py       OpenRouterEmbedder, HashingEmbedder, embedding text builder
│   ├── vector_store.py     ChromaVectorStore, InMemoryVectorStore
│   ├── embedding_sync.py   Embeds new chunks, removes stale vectors
│   ├── episode_report.py   Episode-level chunking and anomaly metadata
│   ├── retriever.py        Hybrid scoring (TF-IDF, BM25, metadata, vectors)
│   ├── query_analysis.py   Years, ranges, entities, intent
│   ├── generation.py       Prompt, citations, references
│   ├── providers.py        OpenRouter chat router with model fallback
│   ├── config.py           Weights, token budget, model config
│   └── ...                 chunk, checkpoints, evaluation, environment, prompts
├── tests/
│   ├── test_rag_system.py  Original tests
│   └── test_embeddings.py  Embedding, vector store and sync tests
├── dataset_clean/          Data
├── requirements.txt  .env.example  docker-compose.yml
```

## Tests

```bash
python -m unittest discover -s tests
```

This runs the tests, including ChromaDB persistence and retrieval checks, without an API key or network access.

The `episode_influence_report.md` format is chunked by episode and indexed in ChromaDB
with anomaly month(s), severity, type, and window metadata. Use `--only-file` and a
separate `--collection-name` to keep this corpus isolated, or `--add-file` to include
it in an existing root's SQLite and Chroma indexes.

## How embedded text is built

A stored line like `year=2022 | criteria=wind | value=5` is embedded as `generation: year: 2022; criteria: wind; value: 5` (file name as topic, separators made readable). Code and prose lines are embedded as they are, with the file name as prefix.

## Known limitations

* The embedding call to OpenRouter was verified with simulated responses only; run the first sync on your machine with your key and check that the vector count matches the chunk count.
* Embedding similarity is weak at telling nearby years or numbers apart. That is why the strict year filter and the metadata score remain.
* Without a year in the question, the lexical TF-IDF step still scores every candidate line, which can take a few seconds on the full dataset.
* Entity detection and category routing are still keyword-based.
* Tune `--embedding-weight` on your own questions; 0.35 is a starting value, not a measured optimum.
