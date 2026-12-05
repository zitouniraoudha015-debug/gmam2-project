
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Optional

from rag.config import ModelConfig
from rag.environment import load_dotenv


class OpenRouterRouter:

    API_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(
        self,
        models: list[ModelConfig],
        project_dir: Optional[Path] = None,
    ):
        self.models = sorted(
            models,
            key=lambda item: item.priority
        )

        self.cooldowns: dict[str, float] = {}
        self.last_model: Optional[str] = None

        load_dotenv(
            project_dir or Path(__file__).resolve().parents[1]
        )

    @staticmethod
    def _is_switch_error(
        status: Optional[int],
        body: str
    ) -> bool:

        if status in {402, 429, 502, 503, 504, 529}:
            return True

        lower = body.lower()

        return any(word in lower for word in (
            "rate limit",
            "quota",
            "too many requests",
            "resource_exhausted",
            "temporarily unavailable",
            "provider returned error",
        ))

    def complete(
        self,
        messages: list[dict],
        temperature: float = 0.2,
    ) -> dict:

        errors = []

        for model in self.models:

            # Skip models currently in cooldown
            if time.time() < self.cooldowns.get(
                model.name, 0
            ):
                continue

            api_key = os.getenv(model.api_key_env)

            if not api_key:
                errors.append(
                    f"{model.name}: missing {model.api_key_env}"
                )
                continue

            payload = json.dumps({
                "model": model.name,
                "messages": messages,
                "temperature": temperature,
            }).encode("utf-8")

            request = urllib.request.Request(
                self.API_URL,
                data=payload,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",

                    # Optional OpenRouter headers
                    "HTTP-Referer": "http://localhost:3000",
                    "X-Title": "RAG System",
                },
                method="POST",
            )

            try:

                with urllib.request.urlopen(
                    request,
                    timeout=60
                ) as response:
                    result = json.loads(
                        response.read().decode("utf-8")
                    )
                    self.last_model = model.name
                    return result

            except urllib.error.HTTPError as exc:

                body = exc.read().decode(
                    "utf-8",
                    errors="replace"
                )

                errors.append(
                    f"{model.name}: HTTP {exc.code}"
                )

                if self._is_switch_error(
                    exc.code,
                    body
                ):

                    self.cooldowns[model.name] = (
                        time.time() + 30
                    )

                    continue

                if exc.code == 401:

                    raise RuntimeError(
                        "OpenRouter rejected the API key "
                        "(HTTP 401). Check OPENROUTER_API_KEY."
                    ) from exc

                if exc.code == 403:

                    raise RuntimeError(
                        "OpenRouter access forbidden "
                        "(HTTP 403). Check API key permissions, "
                        "model access, or provider restrictions."
                    ) from exc

                raise RuntimeError(
                    f"OpenRouter request failed for "
                    f"{model.name}: HTTP {exc.code}: {body}"
                ) from exc

            except urllib.error.URLError as exc:

                errors.append(
                    f"{model.name}: {exc.reason}"
                )

                self.cooldowns[model.name] = (
                    time.time() + 10
                )

                continue

        raise RuntimeError(
            "No OpenRouter model is currently available. "
            + " | ".join(errors)
        )
