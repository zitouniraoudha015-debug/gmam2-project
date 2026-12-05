"""
Optional LLM narrative for each episode dossier.

Put this file at: src/event_analysis/llm_narrative.py

Works with any OpenAI-compatible endpoint (OpenRouter by default).
Config comes from the TEI_LLM_* environment variables:
    TEI_LLM_BASE_URL, TEI_LLM_MODEL, TEI_LLM_API_KEY

Design rules:
- The LLM only writes prose. Statistics and evidence labels stay computed in code.
- Results are cached per episode, so reruns are free and a small daily quota
  (e.g. 50 free requests/day) can be spread over several days.
- Any failure (no credits, rate limit, network) falls back to the
  template-only report; the script never crashes because of the LLM.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path

import requests

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


SYSTEM_PROMPT = (
    "You write short analytical summaries for an electricity-anomaly "
    "dossier about Tunisia. Rules:\n"
    "1. Use ONLY the dossier text and the numbered sources provided. "
    "Do not add outside facts.\n"
    "2. Temporal alignment is not causality. Use wording such as "
    "'coincides with', 'is consistent with', 'may be related to'. "
    "Never state that a source caused the anomaly.\n"
    "3. Cite sources as [n] using the numbers given. Do not cite anything "
    "not in the list.\n"
    "4. Do not change, upgrade or reinterpret the evidence level; report it "
    "as given.\n"
    "5. If the evidence is thin (headlines only, no drivers), say so plainly.\n"
    "6. Maximum 120 words, one paragraph, no headings."
)


class NarrativeClient:
    def __init__(self, cache_path, max_calls: int = 45):
        self.base_url = os.getenv(
            "TEI_LLM_BASE_URL", "https://openrouter.ai/api/v1"
        ).rstrip("/")
        self.model = os.getenv("TEI_LLM_MODEL", "")
        self.api_key = os.getenv("TEI_LLM_API_KEY", "")
        self.cache_path = Path(cache_path)
        self.max_calls = max_calls
        self.calls = 0
        self.disabled = not (self.api_key and self.model)
        self.cache: dict = {}

        if self.cache_path.exists():
            try:
                self.cache = json.loads(
                    self.cache_path.read_text(encoding="utf-8")
                )
            except Exception:
                print("WARNING: narrative cache unreadable; starting empty")

        if self.disabled:
            print(
                "WARNING: TEI_LLM_API_KEY / TEI_LLM_MODEL not set; "
                "narratives disabled (cached ones are still used)"
            )

    # ------------------------------------------------------------------

    def narrate(self, episode_id, dossier: str, news, policy_news):
        prompt = self._build_prompt(dossier, news, policy_news)
        key = hashlib.sha256(
            (self.model + prompt).encode("utf-8")
        ).hexdigest()

        cached = self.cache.get(str(episode_id))
        if cached and cached.get("key") == key:
            return cached["text"]

        if self.disabled or self.calls >= self.max_calls:
            return None

        text = self._call(prompt)
        if text:
            self.cache[str(episode_id)] = {
                "key": key,
                "model": self.model,
                "text": text,
            }
            self._save()
        return text

    # ------------------------------------------------------------------

    @staticmethod
    def _build_prompt(dossier, news, policy_news):
        sources = []
        for i, item in enumerate(list(news) + list(policy_news), start=1):
            sources.append(
                f"[{i}] {item.get('published')} | {item.get('source')} | "
                f"{item.get('title')}"
            )

        return (
            "DOSSIER:\n"
            + str(dossier)[:6000]
            + "\n\nSOURCES:\n"
            + ("\n".join(sources) if sources else "(none retrieved)")
            + "\n\nWrite the summary."
        )

    def _call(self, prompt):
        payload = {
            "model": self.model,
            "temperature": 0,
            "max_tokens": 800,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        for attempt in range(2):
            self.calls += 1
            try:
                response = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=90,
                )
            except requests.RequestException as exc:
                print("WARNING: LLM request failed:", exc)
                return None

            if response.status_code == 429 and attempt == 0:
                time.sleep(20)  # per-minute limit; retry once
                continue

            if response.status_code in (401, 402, 403, 429):
                print(
                    f"WARNING: LLM returned {response.status_code} "
                    "(auth / no credits / rate limit); disabling narratives "
                    "for this run. Cached results are kept."
                )
                self.disabled = True
                return None

            if not response.ok:
                print("WARNING: LLM error:", response.status_code)
                return None

            try:
                text = response.json()["choices"][0]["message"]["content"]
            except Exception:
                print("WARNING: unexpected LLM response shape")
                return None

            return (text or "").strip() or None

        return None

    def _save(self):
        self.cache_path.write_text(
            json.dumps(self.cache, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )