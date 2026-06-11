from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import Prospect, TargetCriteria


class SearchProvider(ABC):
    """Interface for finding prospects and gathering raw research material.

    Implement this interface to plug in a real data source (e.g. Tavily,
    SerpAPI, Apollo, Clearbit, ZoomInfo, or a CRM export).
    """

    @abstractmethod
    def find_prospects(self, criteria: TargetCriteria) -> list[Prospect]:
        """Return candidate prospects matching the given criteria."""

    @abstractmethod
    def gather_snippets(self, prospect: Prospect) -> list[str]:
        """Return raw text snippets (news, website copy, etc.) about a prospect's company."""
