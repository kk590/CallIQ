import os
from typing import Optional, Any
from utils.models import CallContext

class LLMService:
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.client = None

        if self.api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
            except Exception as e:
                print(f"Failed to initialize OpenAI client: {e}. Falling back to smart offline mode.")
                self.client = None

    def is_available(self) -> bool:
        return self.client is not None

    def generate(self, prompt: str, context: Optional[CallContext] = None, max_tokens: int = 150) -> str:
        """
        Generates text using OpenAI if configured, or falls back to smart offline heuristic response.
        """
        if self.client:
            try:
                system_msg = (
                    "You are CallIQ, an elite AI Sales Voice Agent. "
                    "You communicate in a professional, warm, concise tone ideal for phone voice conversations. "
                    "Keep responses under 35 words so they feel like natural human speech."
                )
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_msg},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=max_tokens,
                    temperature=0.7
                )
                return response.choices[0].message.content.strip()
            except Exception as e:
                print(f"OpenAI API call failed: {e}. Utilizing fallback response.")

        if context and context.lead:
            name = context.lead.name
            company = context.lead.company
        else:
            name = "there"
            company = "your business"

        return (
            f"Thanks {name}. At CallIQ, we empower teams at {company} to streamline outbound calls, "
            "handling discovery, objections, and meeting bookings instantly."
        )
