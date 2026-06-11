from __future__ import annotations

import csv
from pathlib import Path

from .models import OutreachDraft

CSV_FIELDS = [
    "company_name",
    "contact_name",
    "contact_title",
    "contact_email",
    "company_website",
    "subject",
    "body",
    "status",
    "research_summary",
]


def export_to_csv(drafts: list[OutreachDraft], path: str | Path) -> int:
    """Write approved/edited drafts to a CSV file. Returns the number of rows written."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    rows = [d for d in drafts if d.status in ("approved", "edited")]

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for draft in rows:
            writer.writerow(
                {
                    "company_name": draft.prospect.company_name,
                    "contact_name": draft.prospect.contact_name,
                    "contact_title": draft.prospect.contact_title,
                    "contact_email": draft.prospect.contact_email,
                    "company_website": draft.prospect.company_website,
                    "subject": draft.subject,
                    "body": draft.body,
                    "status": draft.status,
                    "research_summary": draft.research.summary,
                }
            )

    return len(rows)
