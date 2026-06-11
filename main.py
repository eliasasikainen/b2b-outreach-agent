from __future__ import annotations

import argparse
import json
import sys

from outreach_agent.config import load_settings
from outreach_agent.models import CompanyProfile, TargetCriteria
from outreach_agent.pipeline import run_pipeline
from outreach_agent.search_providers.mock import MockSearchProvider
from outreach_agent.search_providers.tavily import TavilySearchProvider


def load_company_profile(path: str) -> CompanyProfile:
    with open(path) as f:
        data = json.load(f)
    return CompanyProfile(**data)


def load_target_criteria(path: str) -> TargetCriteria:
    with open(path) as f:
        data = json.load(f)
    return TargetCriteria(**data)


def build_search_provider(settings):
    if settings.search_provider == "tavily":
        if not settings.tavily_api_key:
            sys.exit("SEARCH_PROVIDER=tavily requires TAVILY_API_KEY to be set.")
        return TavilySearchProvider(settings.tavily_api_key)
    return MockSearchProvider()


def main() -> None:
    parser = argparse.ArgumentParser(description="B2B outreach agent")
    parser.add_argument("--sender", required=True, help="Path to sender company profile JSON")
    parser.add_argument("--criteria", required=True, help="Path to target criteria JSON")
    parser.add_argument("--output", default="output/outreach.csv", help="Path to output CSV")
    args = parser.parse_args()

    settings = load_settings()
    if not settings.anthropic_api_key:
        sys.exit("ANTHROPIC_API_KEY environment variable is required.")

    sender = load_company_profile(args.sender)
    criteria = load_target_criteria(args.criteria)
    search_provider = build_search_provider(settings)

    run_pipeline(sender, criteria, search_provider, settings, args.output)


if __name__ == "__main__":
    main()
