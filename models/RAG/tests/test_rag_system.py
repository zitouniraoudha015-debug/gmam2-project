import tempfile
import unittest
from pathlib import Path

from rag.assistant import RAGAssistant
from rag.checkpoints import save_checkpoint
from rag.chunk import estimate_tokens
from rag.indexer import RAGIndex
from rag.retriever import Retriever
from rag.query_analysis import analyze_query
from rag.evaluation import precision_at_k, recall_at_k, reciprocal_rank, year_accuracy
from rag.generation import deduplicate_chunks, ResponseGenerator


class RAGSystemTests(unittest.TestCase):
    def test_line_chunks_and_category_routing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            code = root / "main.py"
            data = root / "generation.csv"
            code.write_text("def calculate():\n    return 42\n", encoding="utf-8")
            data.write_text("year,value\n2025,100\n", encoding="utf-8")

            index = RAGIndex(root)
            self.assertEqual(index.rebuild(), 3)
            retriever = Retriever(index.db)
            code_chunks = retriever.retrieve(
                "Where is calculate?",
                categories=["code"],
                top_k=5,
            )
            data_chunks = retriever.retrieve(
                "What is the 2025 value?",
                categories=["data"],
                top_k=5,
            )
            self.assertTrue(any("main.py" in chunk.file_path for chunk in code_chunks))
            self.assertTrue(any("generation.csv" in chunk.file_path for chunk in data_chunks))
            index.close()

    def test_route_prefers_code_for_bug_queries(self):
        index = RAGIndex(Path(tempfile.gettempdir()))
        retriever = Retriever(index.db)
        self.assertIn("code", retriever.route_categories("Fix this API bug"))
        index.close()

    def test_checkpoint_file_is_created(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "main.py").write_text("def unfinished():\n    pass\n", encoding="utf-8")
            assistant = RAGAssistant(root, state_dir=root / "state")
            assistant.index.rebuild()
            chunks = assistant.retriever.retrieve("unfinished", top_k=2)
            checkpoint = save_checkpoint(root / "state", "Finish this function", chunks)
            self.assertTrue(checkpoint.exists())
            self.assertIn("Original request", checkpoint.read_text(encoding="utf-8"))
            assistant.close()

    def test_token_estimator_has_positive_output(self):
        self.assertGreater(estimate_tokens("abc"), 0)
        self.assertEqual(estimate_tokens(""), 0)

    def test_exact_year_and_range_analysis(self):
        exact = analyze_query("What was electricity production in 2024?")
        self.assertEqual(exact.years, (2024,))
        comparison = analyze_query("Compare 2022 and 2024 energy production.")
        self.assertEqual(comparison.years, (2022, 2024))
        self.assertEqual(comparison.intent, "comparison")
        ranged = analyze_query("Compare energy from 2020-2024.")
        self.assertEqual(ranged.years, (2020, 2021, 2022, 2023, 2024))
        self.assertIsNone(analyze_query("Explain Tunisia's energy mix").year_range)

    def test_hybrid_retrieval_year_filter_and_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "energy.csv").write_text(
                "year,criteria,value\n"
                "2022,Electricity production,100\n"
                "2024,Electricity production,140\n",
                encoding="utf-8",
            )
            index = RAGIndex(root)
            index.rebuild()
            retriever = Retriever(index.db)

            chunks = retriever.retrieve(
                "What was electricity production in 2024?",
                top_k=5,
            )
            self.assertTrue(chunks)
            self.assertTrue(all(2024 in chunk.reporting_years for chunk in chunks))
            self.assertEqual(chunks[0].reporting_years, (2024,))
            self.assertGreaterEqual(
                year_accuracy(chunks, 2024),
                0.0,
            )
            index.close()

    def test_missing_year_does_not_substitute(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "energy.csv").write_text(
                "year,criteria,value\n2022,production,100\n",
                encoding="utf-8",
            )
            index = RAGIndex(root)
            index.rebuild()
            retriever = Retriever(index.db)
            chunks = retriever.retrieve("Production in 2024?", top_k=5)
            self.assertEqual(chunks, [])
            self.assertEqual(retriever.closest_available_year(2024), 2022)
            index.close()

    def test_retrieval_metrics(self):
        relevant = {"a", "b"}
        ranked = ["x", "a", "b"]
        self.assertAlmostEqual(precision_at_k(relevant, ranked, 3), 2 / 3)
        self.assertEqual(recall_at_k(relevant, ranked, 3), 1.0)
        self.assertEqual(reciprocal_rank(relevant, ranked), 0.5)

    def test_generation_returns_coherent_answer_and_references(self):
        class FakeRouter:
            def complete(self, messages):
                return {
                    "choices": [{
                        "message": {
                            "content": "Electricity production was 140 GWh in 2024 [C1]."
                        }
                    }]
                }

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "energy.csv").write_text(
                "year,criteria,value,unit\n"
                "2024,Electricity production,140,GWh\n",
                encoding="utf-8",
            )
            index = RAGIndex(root)
            index.rebuild()
            retriever = Retriever(index.db)
            chunks = retriever.retrieve(
                "What was electricity production in 2024?",
                top_k=3,
            )
            result = ResponseGenerator().generate(
                "What was electricity production in 2024?",
                chunks,
                FakeRouter(),
            )
            self.assertIn("[C1]", result.answer)
            self.assertIn("References:", result.answer)
            self.assertEqual(len(result.references), len(chunks))
            self.assertEqual(
                len(result.references),
                len(deduplicate_chunks(chunks)),
            )
            index.close()


if __name__ == "__main__":
    unittest.main()
