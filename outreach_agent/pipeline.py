from __future__ import annotations

from anthropic import Anthropic

from .config import Settings
from .csv_export import export_to_csv
from .drafting import DraftingAgent
from .models import CompanyProfile, OutreachDraft, TargetCriteria
from .research import ResearchAgent
from .review import review_drafts
from .search_providers.base import SearchProvider


def run_pipeline(
    sender: CompanyProfile,
    criteria: TargetCriteria,
    search_provider: SearchProvider,
    settings: Settings,
    output_path: str,
) -> int:
    """Run the full search -> research -> draft -> review -> export pipeline.

    Returns the number of drafts written to the output CSV.
    """
    client = Anthropic(api_key=settings.anthropic_api_key)
    research_agent = ResearchAgent(client, settings.anthropic_model)
    drafting_agent = DraftingAgent(client, settings.anthropic_model)

    print(
        f"Searching for prospects matching: {criteria.industry}, "
        f"{criteria.company_size} employees, {criteria.region}..."
    )
    prospects = search_provider.find_prospects(criteria)
    print(f"Found {len(prospects)} prospect(s).")

    drafts: list[OutreachDraft] = []
    for prospect in prospects:
        print(f"Researching {prospect.company_name}...")
        snippets = search_provider.gather_snippets(prospect)
        research = research_agent.research(prospect, snippets)

        print(f"Drafting outreach for {prospect.company_name}...")
        draft = drafting_agent.draft(sender, prospect, research)
        drafts.append(draft)

    print("\nStarting human review. Nothing is saved until you approve it.\n")
    reviewed = review_drafts(drafts, sender, drafting_agent)

    count = export_to_csv(reviewed, output_path)
    print(f"\nSaved {count} approved/edited draft(s) to {output_path}")
    return count
