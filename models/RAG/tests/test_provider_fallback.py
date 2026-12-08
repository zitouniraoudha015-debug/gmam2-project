"""OpenRouterRouter falls back to the next model when one times out mid-response."""
import io
import json
import unittest
from unittest import mock

from rag.config import ModelConfig
from rag.providers import OpenRouterRouter


class _Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class TimeoutFallbackTests(unittest.TestCase):
    def test_read_timeout_moves_to_next_model_and_uses_its_url(self):
        models = [
            ModelConfig("slow", "TEST_KEY", 1000, 0, "https://example.test/v1/chat/completions"),
            ModelConfig("fast", "TEST_KEY", 1000, 1),
        ]
        calls = []

        def fake_urlopen(request, timeout):
            calls.append((request.full_url, timeout))
            if len(calls) == 1:
                raise TimeoutError("The read operation timed out")
            body = {"choices": [{"message": {"content": "ok"}}]}
            return _Response(json.dumps(body).encode())

        with mock.patch.dict("os.environ", {"TEST_KEY": "k"}), \
                mock.patch("rag.providers.urllib.request.urlopen", fake_urlopen):
            router = OpenRouterRouter(models, timeout=7)
            result = router.complete([{"role": "user", "content": "hi"}])

        self.assertEqual(result["choices"][0]["message"]["content"], "ok")
        self.assertEqual(router.last_model, "fast")
        self.assertEqual(calls, [("https://example.test/v1/chat/completions", 7), (OpenRouterRouter.API_URL, 7)])


if __name__ == "__main__":
    unittest.main()
