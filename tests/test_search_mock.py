from outreach_agent.models import TargetCriteria
from outreach_agent.search_providers.mock import MockSearchProvider


def test_find_prospects_respects_max_results():
    provider = MockSearchProvider()
    criteria = TargetCriteria(
        industry="fintech",
        company_size="11-50",
        region="Europe",
        job_titles=["CTO", "VP Engineering"],
        max_results=3,
    )

    prospects = provider.find_prospects(criteria)

    assert len(prospects) == 3
    assert all(p.company_name.startswith("Fintech Co") for p in prospects)
    assert prospects[0].contact_title == "CTO"
    assert prospects[1].contact_title == "VP Engineering"


def test_gather_snippets_returns_nonempty_list():
    provider = MockSearchProvider()
    criteria = TargetCriteria(
        industry="fintech",
        company_size="11-50",
        region="Europe",
        job_titles=["CTO"],
        max_results=1,
    )
    prospect = provider.find_prospects(criteria)[0]

    snippets = provider.gather_snippets(prospect)

    assert len(snippets) > 0
    assert all(isinstance(s, str) and s for s in snippets)
