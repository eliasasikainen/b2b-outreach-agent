from __future__ import annotations

import json

from anthropic import Anthropic

from .models import CompanyProfile, OutreachDraft, Prospect, ResearchNotes

DRAFTING_SYSTEM_PROMPT = """You are an expert B2B sales development \
representative. Write a short, personalized cold outreach email from the \
sender to the prospect. Requirements:
- Reference at least one specific detail from the research notes.
- Connect the sender's value proposition to a plausible need of the prospect.
- Keep the body under 150 words, no more than 3 short paragraphs.
- Match the requested tone.
- End with a low-friction call to action (e.g. a short call or reply).
- Do not use generic filler like "I hope this email finds you well".

Respond ONLY with JSON of the form:
{"subject": "...", "body": "..."}"""


class DraftingAgent:
    def __init__(self, client: Anthropic, model: str):
        self._client = client
        self._model = model

    def draft(
        self,
        sender: CompanyProfile,
        prospect: Prospect,
        research: ResearchNotes,
    ) -> OutreachDraft:
        user_content = self._build_prompt(sender, prospect, research)

        message = self._client.messages.create(
            model=self._model,
            max_tokens=512,
            system=DRAFTING_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_content}],
        )

        data = _parse_json_response(message.content[0].text)
        return OutreachDraft(
            prospect=prospect,
            research=research,
            subject=data.get("subject", ""),
            body=data.get("body", ""),
        )

    def regenerate(
        self,
        sender: CompanyProfile,
        draft: OutreachDraft,
        feedback: str,
    ) -> OutreachDraft:
        """Regenerate a draft, incorporating reviewer feedback."""
        user_content = (
            f"Here is a previous draft:\n\nSubject: {draft.subject}\n\n{draft.body}\n\n"
            f"Reviewer feedback: {feedback or '(no specific feedback, just try again)'}\n\n"
            f"Sender tone: {sender.tone}\n"
            f"Rewrite the email taking the feedback into account. "
            f'Respond ONLY with JSON of the form: {{"subject": "...", "body": "..."}}'
        )
        message = self._client.messages.create(
            model=self._model,
            max_tokens=512,
            system=DRAFTING_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_content}],
        )
        data = _parse_json_response(message.content[0].text)
        draft.subject = data.get("subject", draft.subject)
        draft.body = data.get("body", draft.body)
        return draft

    @staticmethod
    def _build_prompt(
        sender: CompanyProfile, prospect: Prospect, research: ResearchNotes
    ) -> str:
        talking_points = "\n".join(f"- {tp}" for tp in research.talking_points)
        return (
            f"SENDER COMPANY\n"
            f"Name: {sender.name}\n"
            f"Website: {sender.website}\n"
            f"Description: {sender.description}\n"
            f"Value proposition: {sender.value_proposition}\n"
            f"Sender contact: {sender.sender_name}, {sender.sender_title} "
            f"({sender.sender_email})\n"
            f"Tone: {sender.tone}\n\n"
            f"PROSPECT\n"
            f"Company: {prospect.company_name}\n"
            f"Contact: {prospect.contact_name or '(unknown contact name)'}, "
            f"{prospect.contact_title}\n"
            f"Website: {prospect.company_website}\n\n"
            f"RESEARCH NOTES\n"
            f"Summary: {research.summary}\n"
            f"Talking points:\n{talking_points}"
        )


def _parse_json_response(text: str) -> dict:
    text = text.strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        return {"subject": "", "body": text}
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return {"subject": "", "body": text}
