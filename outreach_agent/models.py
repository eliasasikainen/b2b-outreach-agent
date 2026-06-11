from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CompanyProfile:
    """Profile of the company sending outreach (the sender's own company)."""

    name: str
    website: str
    description: str
    value_proposition: str
    sender_name: str
    sender_title: str
    sender_email: str
    tone: str = "professional, concise, friendly"


@dataclass
class TargetCriteria:
    """Criteria describing the kind of prospects to find."""

    industry: str
    company_size: str
    region: str
    job_titles: list[str]
    keywords: list[str] = field(default_factory=list)
    max_results: int = 10


@dataclass
class Prospect:
    """A candidate company/contact to reach out to."""

    company_name: str
    contact_name: str
    contact_title: str
    company_website: str = ""
    contact_email: str = ""
    source: str = ""


@dataclass
class ResearchNotes:
    """Synthesized research about a prospect, used to personalize outreach."""

    summary: str
    talking_points: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)


@dataclass
class OutreachDraft:
    """A drafted outreach message awaiting (or after) human review."""

    prospect: Prospect
    research: ResearchNotes
    subject: str
    body: str
    status: str = "pending"  # pending, approved, edited, rejected, skipped
