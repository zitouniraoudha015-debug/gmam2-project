import io
import json
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from rag.assistant import RAGAssistant
from rag.cli import build_vector_backend
from rag.config import HybridWeights
from rag.embedding_sync import sync_embeddings
from rag.embeddings import HashingEmbedder, OpenRouterEmbedder, chunk_embedding_text
from rag.episode_report import extract_episode_metadata, iter_episode_chunks
from rag.indexer import RAGIndex
from rag.retriever import Retriever
from rag.vector_store import ChromaVectorStore, InMemoryVectorStore, VectorRow


class ConceptEmbedder:
    """Tiny fake semantic model: 'power' and 'electricity' share a concept."""
    name = "fake-concept"
    dimensions = 3

    def embed(self, texts):
        vectors = []
        for text in texts:
            lower = text.lower()
            vectors.append([
                1.0 if ("electricity" in lower or "power" in lower) else 0.0,
                1.0 if "gas" in lower else 0.0,
                0.1,
            ])
        return vectors


class FailingEmbedder:
    name = "failing"
    dimensions = 3

    def embed(self, texts):
        raise RuntimeError("network down")


def make_corpus(directory: Path) -> None:
    (directory / "energy.csv").write_text(
        "year,criteria,value\n"
        "2022,electricity production,20000\n"
        "2022,gas consumption,5000\n",
        encoding="utf-8",
    )


class WeightsTests(unittest.TestCase):
    def test_lexical_weights_normalized_and_embedding_validated(self):
        weights = HybridWeights(semantic=2, keyword=1, metadata=1, embedding=0.4)
        self.assertAlmostEqual(weights.semantic + weights.keyword + weights.metadata, 1.0)
        self.assertEqual(weights.embedding, 0.4)
        with self.assertRaises(ValueError):
            HybridWeights(embedding=1.5)

    def test_zero_embedding_weight_skips_backend_setup(self):
        from argparse import Namespace

        embedder, store = build_vector_backend(Namespace(embedding_weight=0), Path(tempfile.gettempdir()))
        self.assertIsNone(embedder)
        self.assertIsNone(store)


class EmbeddingTextTests(unittest.TestCase):
    def test_data_rows_are_made_readable(self):
        raw = "datasets/electricity/generation.csv:2\nyear=2022 | criteria=wind | value=5"
        text = chunk_embedding_text(raw, "data")
        self.assertEqual(text, "generation: year: 2022; criteria: wind; value: 5")

    def test_code_lines_are_not_rewritten(self):
        raw = "a/main.py:1\nx = 1"
        self.assertEqual(chunk_embedding_text(raw, "code"), "main: x = 1")


class HashingEmbedderTests(unittest.TestCase):
    def test_deterministic_normalized_and_similarity(self):
        embedder = HashingEmbedder(64)
        a1, a2, b = embedder.embed(["solar power plant", "solar power plant", "gas pipeline"])
        self.assertEqual(a1, a2)
        self.assertAlmostEqual(sum(x * x for x in a1), 1.0, places=6)
        store = InMemoryVectorStore()
        store.ensure_ready("hashing", 64)
        store.upsert([
            VectorRow("a", "f", "data", (), a1),
            VectorRow("b", "f", "data", (), b),
        ])
        self.assertEqual(store.search(a1, 2)[0][0], "a")


class OpenRouterEmbedderTests(unittest.TestCase):
    def _response(self, vectors):
        body = json.dumps({"data": [
            {"index": i, "embedding": v} for i, v in reversed(list(enumerate(vectors)))
        ]}).encode()
        response = mock.MagicMock()
        response.read.return_value = body
        response.__enter__.return_value = response
        return response

    def test_batches_payload_and_index_order(self):
        embedder = OpenRouterEmbedder(dimensions=2, batch_size=2)
        calls = []

        def fake_urlopen(request, timeout=0):
            payload = json.loads(request.data.decode())
            calls.append(payload)
            return self._response([[float(len(t)), 0.0] for t in payload["input"]])

        with mock.patch.dict(os.environ, {"OPENROUTER_API_KEY": "k"}), \
                mock.patch("urllib.request.urlopen", fake_urlopen):
            vectors = embedder.embed(["a", "bb", "ccc"])
        self.assertEqual([len(c["input"]) for c in calls], [2, 1])
        self.assertEqual(calls[0]["model"], "openai/text-embedding-3-small")
        self.assertEqual(calls[0]["dimensions"], 2)
        self.assertEqual(vectors, [[1.0, 0.0], [2.0, 0.0], [3.0, 0.0]])

    def test_retries_rate_limit_then_succeeds(self):
        embedder = OpenRouterEmbedder(dimensions=2)
        attempts = {"n": 0}

        def fake_urlopen(request, timeout=0):
            attempts["n"] += 1
            if attempts["n"] == 1:
                raise urllib.error.HTTPError("u", 429, "rate", {}, io.BytesIO(b"rate limit"))
            return self._response([[1.0, 0.0]])

        with mock.patch.dict(os.environ, {"OPENROUTER_API_KEY": "k"}), \
                mock.patch("urllib.request.urlopen", fake_urlopen), \
                mock.patch("time.sleep"):
            self.assertEqual(embedder.embed(["x"]), [[1.0, 0.0]])
        self.assertEqual(attempts["n"], 2)

    def test_wrong_dimension_and_missing_key_fail_clearly(self):
        embedder = OpenRouterEmbedder(dimensions=3)
        with mock.patch.dict(os.environ, {"OPENROUTER_API_KEY": "k"}), \
                mock.patch("urllib.request.urlopen",
                           lambda r, timeout=0: self._response([[1.0, 0.0]])):
            with self.assertRaisesRegex(RuntimeError, "dimensions"):
                embedder.embed(["x"])
        env = {k: v for k, v in os.environ.items() if k != "OPENROUTER_API_KEY"}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch("rag.embeddings.load_dotenv"):
            with self.assertRaisesRegex(RuntimeError, "OPENROUTER_API_KEY"):
                OpenRouterEmbedder(dimensions=3).embed(["x"])


class SyncAndRetrievalTests(unittest.TestCase):
    def test_disabled_embeddings_keep_startup_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_corpus(root)
            index = RAGIndex(root)
            index.rebuild()
            retriever = Retriever(index.db, embedder=ConceptEmbedder(),
                                  vector_store=InMemoryVectorStore())
            retriever.disable_embeddings("database unavailable")
            self.assertTrue(retriever.retrieve(
                "electricity production 2022", categories=["data"]
            ))
            self.assertFalse(retriever.last_retrieval_info["embeddings_used"])
            self.assertEqual(
                retriever.last_retrieval_info["warning"], "database unavailable"
            )
            index.close()

    def test_sync_adds_removes_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_corpus(root)
            index = RAGIndex(root)
            index.rebuild()
            store = InMemoryVectorStore()
            store.ensure_ready("fake-concept", 3)
            first = sync_embeddings(index.db, ConceptEmbedder(), store)
            self.assertEqual((first["added"], first["removed"], store.count()), (2, 0, 2))
            again = sync_embeddings(index.db, ConceptEmbedder(), store)
            self.assertEqual((again["added"], again["removed"]), (0, 0))
            (root / "energy.csv").write_text(
                "year,criteria,value\n2022,electricity production,20000\n", encoding="utf-8")
            os.utime(root / "energy.csv", (1, 1))
            index.incremental_rebuild()
            third = sync_embeddings(index.db, ConceptEmbedder(), store)
            self.assertEqual(third["removed"], 1)
            self.assertEqual(store.count(), 1)
            index.close()

    def test_embeddings_rescue_a_paraphrased_question(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_corpus(root)
            index = RAGIndex(root)
            index.rebuild()
            store = InMemoryVectorStore()
            store.ensure_ready("fake-concept", 3)
            sync_embeddings(index.db, ConceptEmbedder(), store)
            question = "power generation in 2022"
            plain = Retriever(index.db)
            with_vectors = Retriever(index.db, embedder=ConceptEmbedder(), vector_store=store)
            top = with_vectors.retrieve(question, top_k=1, categories=["data"])
            self.assertIn("electricity production", top[0].text)
            self.assertTrue(with_vectors.last_retrieval_info["embeddings_used"])
            plain.retrieve(question, top_k=1, categories=["data"])
            self.assertFalse(plain.last_retrieval_info["embeddings_used"])
            index.close()

    def test_year_filter_still_applies_with_embeddings(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "energy.csv").write_text(
                "year,criteria,value\n2018,electricity production,1\n"
                "2022,electricity production,2\n", encoding="utf-8")
            index = RAGIndex(root)
            index.rebuild()
            store = InMemoryVectorStore()
            store.ensure_ready("fake-concept", 3)
            sync_embeddings(index.db, ConceptEmbedder(), store)
            retriever = Retriever(index.db, embedder=ConceptEmbedder(), vector_store=store)
            chunks = retriever.retrieve("electricity 2022", top_k=5, categories=["data"])
            self.assertTrue(chunks)
            self.assertTrue(all(2022 in c.reporting_years for c in chunks))
            index.close()

    def test_embedding_failure_falls_back_to_lexical(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_corpus(root)
            index = RAGIndex(root)
            index.rebuild()
            store = InMemoryVectorStore()
            store.ensure_ready("fake-concept", 3)
            retriever = Retriever(index.db, embedder=FailingEmbedder(), vector_store=store)
            chunks = retriever.retrieve("gas consumption 2022", top_k=2, categories=["data"])
            self.assertTrue(chunks)
            self.assertIn("network down", retriever.last_retrieval_info["warning"])
            index.close()

    def test_assistant_reports_retrieval_info(self):
        class Router:
            last_model = "fake"

            def complete(self, messages, temperature=0.2):
                return {"choices": [{"message": {"content": "Production was 20000 [C1]."}}]}

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_corpus(root)
            store = InMemoryVectorStore()
            store.ensure_ready("fake-concept", 3)
            assistant = RAGAssistant(root, embedder=ConceptEmbedder(), vector_store=store)
            assistant.index.rebuild()
            assistant.sync_embeddings()
            result = assistant.ask("electricity production 2022", Router())
            self.assertTrue(result["retrieval"]["embeddings_used"])
            assistant.close()


class ChromaVectorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.store = ChromaVectorStore(self.directory.name)
        self.store.ensure_ready("fake-concept", 3, reset=True)

    def tearDown(self):
        self.store.close()

    def test_upsert_search_filters_delete(self):
        self.store.upsert([
            VectorRow(
                "e22", "f.csv", "data", (2022,), [1, 0, 0.1],
                anomaly_date="2022-10",
                anomaly_dates=("2022-10",),
                anomaly_severity="STRONG",
                anomaly_type="production",
            ),
            VectorRow("e18", "f.csv", "data", (2018,), [1, 0, 0.1]),
            VectorRow("g22", "f.csv", "data", (2022,), [0, 1, 0.1]),
            VectorRow("c1", "m.py", "code", (), [1, 0, 0.1]),
        ])
        self.assertEqual(self.store.count(), 4)
        self.assertEqual(self.store.existing_ids(), {"e22", "e18", "g22", "c1"})
        best = self.store.search([1, 0, 0.1], limit=2)
        self.assertEqual(len(best), 2)
        self.assertAlmostEqual(best[0][1], 1.0, places=4)
        by_year = self.store.search([1, 0, 0.1], limit=5, years=[2022])
        self.assertEqual({i for i, _ in by_year}, {"e22", "g22"})
        by_cat = self.store.search([1, 0, 0.1], limit=5, categories=["code"])
        self.assertEqual([i for i, _ in by_cat], ["c1"])
        by_anomaly = self.store.search(
            [1, 0, 0.1],
            limit=5,
            anomaly_dates=["2022-10"],
            anomaly_severity="STRONG",
            anomaly_type="production",
        )
        self.assertEqual([i for i, _ in by_anomaly], ["e22"])
        self.store.upsert([VectorRow("g22", "f.csv", "data", (2022,), [1, 0, 0.1])])
        self.assertEqual(self.store.count(), 4)
        self.store.delete_ids(["e18", "c1"])
        self.assertEqual(self.store.existing_ids(), {"e22", "g22"})

    def test_existing_ids_reads_large_collections_in_pages(self):
        expected = [f"chunk-{index}" for index in range(1101)]

        class PagedCollection:
            def __init__(self):
                self.calls = []

            def get(self, *, limit, offset, include):
                self.calls.append((limit, offset, include))
                return {"ids": expected[offset:offset + limit]}

        collection = PagedCollection()
        self.store._collection = collection

        self.assertEqual(self.store.existing_ids(), set(expected))
        self.assertEqual(
            collection.calls,
            [(500, 0, []), (500, 500, []), (500, 1000, [])],
        )

    def test_model_change_requires_reset(self):
        with self.assertRaisesRegex(RuntimeError, "reset-vectors"):
            self.store.ensure_ready("other-model", 3)
        self.store.ensure_ready("other-model", 4, reset=True)
        self.assertEqual(self.store.count(), 0)

    def test_full_pipeline_with_chroma(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_corpus(root)
            index = RAGIndex(root)
            index.rebuild()
            sync_embeddings(index.db, ConceptEmbedder(), self.store)
            retriever = Retriever(index.db, embedder=ConceptEmbedder(), vector_store=self.store)
            top = retriever.retrieve("power generation in 2022", top_k=1, categories=["data"])
            self.assertIn("electricity production", top[0].text)
            self.assertTrue(retriever.last_retrieval_info["embeddings_used"])
            index.close()

    def test_episode_report_is_chunked_and_indexed_by_anomaly_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = root / "episode_influence_report.md"
            report.write_text(
                "## Consommation\n"
                "#### CONS-2019-10: consommation, above expected\n"
                "- Window: 2019-08 to 2019-10 (2 lead months + "
                "1 anomalous month(s): 2019-10)\n"
                "- **M2 severity: CONFIRMED**\n"
                "Electricity consumption anomaly.\n\n"
                "#### PROD-2020-04: production, below expected\n"
                "- Window: 2020-02 to 2020-04 (2 lead months + "
                "1 anomalous month(s): 2020-04)\n"
                "- **M2 severity: STRONG**\n"
                "Electricity production anomaly.\n",
                encoding="utf-8",
            )
            index = RAGIndex(root, source_file=report)
            store = ChromaVectorStore(
                Path(directory) / "chroma",
                collection_name="episode_influence_report_test",
            )
            try:
                self.assertEqual(index.rebuild(), 2)
                store.ensure_ready("fake-concept", 3)
                stats = sync_embeddings(index.db, ConceptEmbedder(), store)
                self.assertEqual(stats["added"], 2)
                self.assertEqual(
                    len(store.search(
                        [1, 0, 0.1],
                        limit=5,
                        anomaly_dates=["2019-10"],
                        anomaly_severity="CONFIRMED",
                        anomaly_type="consommation",
                    )),
                    1,
                )
                self.assertEqual(
                    len(store.search(
                        [1, 0, 0.1],
                        limit=5,
                        anomaly_dates=["2020-04"],
                        anomaly_severity="STRONG",
                        anomaly_type="production",
                    )),
                    1,
                )
                retriever = Retriever(
                    index.db, embedder=ConceptEmbedder(), vector_store=store
                )
                results = retriever.retrieve(
                    "confirmed consommation anomaly 2019-10", top_k=5
                )
                self.assertEqual(len(results), 1)
                self.assertIn("CONS-2019-10", results[0].text)
                self.assertTrue(retriever.last_retrieval_info["embeddings_used"])
                results = retriever.retrieve(
                    "strong production anomaly 2020-04", top_k=5
                )
                self.assertEqual(len(results), 1)
                self.assertIn("PROD-2020-04", results[0].text)
                self.assertTrue(retriever.last_retrieval_info["embeddings_used"])
            finally:
                index.close()
                store.close()

    def test_external_report_is_appended_and_survives_reopen_and_rebuild(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / "primary"
            root.mkdir()
            make_corpus(root)
            report_dir = base / "reports"
            report_dir.mkdir()
            report = report_dir / "episode_influence_report.md"
            report.write_text(
                "#### PROD-2020-04: production, below expected\n"
                "- Window: 2020-02 to 2020-04 "
                "(2 lead months + 1 anomalous month(s): 2020-04)\n"
                "- **M2 severity: STRONG**\n"
                "Electricity production anomaly.\n",
                encoding="utf-8",
            )

            standalone = RAGIndex(
                report_dir, db_path=base / "standalone.sqlite", source_file=report
            )
            primary = RAGIndex(root)
            store = InMemoryVectorStore()
            try:
                self.assertEqual(primary.rebuild(), 2)
                store.ensure_ready("fake-concept", 3)
                initial = sync_embeddings(primary.db, ConceptEmbedder(), store)
                self.assertEqual(
                    (initial["added"], initial["removed"], store.count()), (2, 0, 2)
                )
            finally:
                primary.close()

            primary = RAGIndex(root, additional_files=[report])
            try:
                standalone.rebuild()
                self.assertEqual(primary.incremental_rebuild(), 1)
                standalone_ids = {
                    row[0] for row in standalone.db.execute(
                        "SELECT chunk_id FROM chunks"
                    )
                }
                primary_report_ids = {
                    row[0] for row in primary.db.execute(
                        "SELECT chunk_id FROM chunks "
                        "WHERE file_path = 'episode_influence_report.md'"
                    )
                }
                self.assertEqual(primary_report_ids, standalone_ids)

                stats = sync_embeddings(primary.db, ConceptEmbedder(), store)
                self.assertEqual((stats["added"], stats["removed"], store.count()), (1, 0, 3))
                retriever = Retriever(
                    primary.db, embedder=ConceptEmbedder(), vector_store=store
                )
                results = retriever.retrieve(
                    "strong production anomaly 2020-04",
                    top_k=5,
                    categories=["documentation"],
                )
                self.assertTrue(any("PROD-2020-04" in chunk.text for chunk in results))
            finally:
                standalone.close()
                primary.close()

            reopened = RAGIndex(root)
            try:
                self.assertEqual(reopened.incremental_rebuild(), 0)
                self.assertEqual(reopened.rebuild(), 3)
                report_rows = reopened.db.execute(
                    "SELECT COUNT(*) FROM chunks "
                    "WHERE file_path = 'episode_influence_report.md'"
                ).fetchone()[0]
                self.assertEqual(report_rows, 1)
            finally:
                reopened.close()

    def test_long_episode_chunks_keep_all_anomaly_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "episode_influence_report.md"
            report.write_text(
                "#### CONS-2019-10: consommation, above expected\n"
                "- Window: 2019-08 to 2019-10 "
                "(2 lead months + 1 anomalous month(s): 2019-10)\n"
                "- **M2 severity: CONFIRMED**\n"
                + ("Evidence. " * 700),
                encoding="utf-8",
            )
            chunks = list(iter_episode_chunks(report))
            self.assertGreater(len(chunks), 1)
            for _, text in chunks:
                metadata = extract_episode_metadata(text)
                self.assertIsNotNone(metadata)
                self.assertEqual(metadata.anomaly_date, "2019-10")
                self.assertEqual(metadata.anomaly_dates, ("2019-10",))
                self.assertEqual(metadata.anomaly_severity, "CONFIRMED")
                self.assertEqual(metadata.anomaly_type, "consommation")


if __name__ == "__main__":
    unittest.main()
