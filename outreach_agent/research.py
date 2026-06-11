from __future__ import annotations

import json

from anthropic import Anthropic

from .models import Prospect, ResearchNotes

RESEARCH_SYSTEM_PROMPT = """You are a B2B sales research assistant. Given raw \
text snippets about a company, produce a concise research summary useful for \
personalizing outreach. Respond ONLY with JSON of the form:
{"summary": "...", "talking_points": ["...", "..."]}

"talking_points" should be 2-4 short, specific facts or hooks that could be \
referenced in a personalized outreach email. If the snippets contain little \
useful information, say so honestly in the summary and keep talking_points \
generic but plausible."""


class ResearchAgent:
    def __init__(self, client: Anthropic, model: str):
        self._client = client
        self._model = model

    def research(self, prospect: Prospect, snippets: list[str]) -> ResearchNotes:
        snippet_text = "\n\n".join(snippets) or "(no information found)"
        message = self._client.messages.create(
            model=self._model,
            max_tokens=512,
            system=RESEARCH_SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Company: {prospect.company_name}\n"
                        f"Website: {prospect.company_website}\n\n"
                        f"Snippets:\n{snippet_text}"
                    ),
                }
            ],
        )
        data = _parse_json_response(message.content[0].text)
        return ResearchNotes(
            summary=data.get("summary", ""),
            talking_points=data.get("talking_points", []),
            sources=[s for s in snippets if s],
        )


def _parse_json_response(text: str) -> dict:
    text = text.strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        return {"summary": text, "talking_points": []}
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return {"summary": text, "talking_points": []}
