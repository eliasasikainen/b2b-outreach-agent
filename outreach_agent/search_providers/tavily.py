from __future__ import annotations

import requests

from ..models import Prospect, TargetCriteria
from .base import SearchProvider

TAVILY_ENDPOINT = "https://api.tavily.com/search"


class TavilySearchProvider(SearchProvider):
    """Search provider backed by the Tavily search API (https://tavily.com).

    Tavily returns web search results/snippets rather than structured contact
    data, so `find_prospects` does a best-effort job of turning matching
    company websites into Prospect records. Contact names and emails will
    usually need to be filled in or enriched separately (e.g. with a
    contact-data provider) before sending outreach.
    """

    def __init__(self, api_key: str):
        self._api_key = api_key

    def _search(self, query: str, max_results: int = 5) -> list[dict]:
        response = requests.post(
            TAVILY_ENDPOINT,
            json={
                "api_key": self._api_key,
                "query": query,
                "max_results": max_results,
            },
            timeout=30,
        )
        response.raise_for_status()
        return response.json().get("results", [])

    def find_prospects(self, criteria: TargetCriteria) -> list[Prospect]:
        titles = " or ".join(criteria.job_titles)
        keywords = " ".join(criteria.keywords)
        query = (
            f"{criteria.industry} companies {criteria.company_size} employees "
            f"{criteria.region} {keywords} {titles}"
        ).strip()

        results = self._search(query, max_results=criteria.max_results)

        prospects = []
        for result in results:
            prospects.append(
                Prospect(
                    company_name=result.get("title", "Unknown company"),
                    contact_name="",
                    contact_title=criteria.job_titles[0] if criteria.job_titles else "",
                    company_website=result.get("url", ""),
                    contact_email="",
                    source="tavily",
                )
            )
        return prospects

    def gather_snippets(self, prospect: Prospect) -> list[str]:
        query = f"{prospect.company_name} company overview news products customers"
        results = self._search(query, max_results=5)
        return [r.get("content", "") for r in results if r.get("content")]
