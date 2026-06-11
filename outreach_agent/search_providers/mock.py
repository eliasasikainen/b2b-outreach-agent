from __future__ import annotations

from ..models import Prospect, TargetCriteria
from .base import SearchProvider


class MockSearchProvider(SearchProvider):
    """Offline provider that fabricates plausible prospects for testing/demos.

    This requires no API keys and produces deterministic output, which is
    useful for trying out the pipeline end-to-end. Swap in a real provider
    (see TavilySearchProvider) for production use.
    """

    def find_prospects(self, criteria: TargetCriteria) -> list[Prospect]:
        prospects = []
        for i in range(1, criteria.max_results + 1):
            title = criteria.job_titles[(i - 1) % len(criteria.job_titles)]
            prospects.append(
                Prospect(
                    company_name=f"{criteria.industry.title()} Co {i}",
                    contact_name=f"Contact Person {i}",
                    contact_title=title,
                    company_website=f"https://example{i}.com",
                    contact_email=f"contact{i}@example{i}.com",
                    source="mock",
                )
            )
        return prospects

    def gather_snippets(self, prospect: Prospect) -> list[str]:
        return [
            f"{prospect.company_name} is a company in the target market, "
            f"focused on growth and operational efficiency.",
            f"{prospect.company_name} recently expanded its team and is "
            f"investing in new tools to support that growth.",
        ]
