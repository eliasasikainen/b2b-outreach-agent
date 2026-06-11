from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    anthropic_api_key: str | None
    anthropic_model: str
    search_provider: str
    tavily_api_key: str | None


def load_settings() -> Settings:
    return Settings(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        anthropic_model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6"),
        search_provider=os.getenv("SEARCH_PROVIDER", "mock").lower(),
        tavily_api_key=os.getenv("TAVILY_API_KEY"),
    )
