
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class OpenRouterTextProvider:

    def __init__(self):

        api_key = os.getenv("OPENROUTER_API_KEY")

        if not api_key:
            raise ValueError(
                "OPENROUTER_API_KEY is missing from .env"
            )

        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )

        # Change this to another model if needed
        self.model = "openai/gpt-4o-mini"

    def generate(
        self,
        prompt: str,
        system_prompt: str = "You are a helpful AI assistant.",
        temperature: float = 0.2,
        max_tokens: int = 1024
    ) -> str:

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )

            result = response.choices[0].message.content

            return result.strip() if result else ""

        except Exception as e:
            print(
                f"[OPENROUTER ERROR] {type(e).__name__}: {e}"
            )
            raise

    def close(self):
        self.client.close()


if __name__ == "__main__":

    provider = OpenRouterTextProvider()

    prompt = """
    Explain Retrieval Augmented Generation (RAG)
    and describe its three main components.
    """

    try:
        result = provider.generate(prompt)

        print("\n========== OPENROUTER RESPONSE ==========\n")
        print(result)

    finally:
        provider.close()
