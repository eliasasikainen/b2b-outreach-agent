import csv

from outreach_agent.csv_export import export_to_csv
from outreach_agent.models import OutreachDraft, Prospect, ResearchNotes


def _make_draft(status: str) -> OutreachDraft:
    prospect = Prospect(
        company_name="Example Co",
        contact_name="Alex Doe",
        contact_title="CTO",
        company_website="https://example.com",
        contact_email="alex@example.com",
    )
    research = ResearchNotes(summary="Growing fast", talking_points=["Recent funding round"])
    return OutreachDraft(
        prospect=prospect,
        research=research,
        subject="Quick idea for Example Co",
        body="Hi Alex, ...",
        status=status,
    )


def test_export_only_includes_approved_and_edited(tmp_path):
    drafts = [
        _make_draft("approved"),
        _make_draft("edited"),
        _make_draft("skipped"),
        _make_draft("pending"),
    ]

    out_path = tmp_path / "out" / "outreach.csv"
    count = export_to_csv(drafts, out_path)

    assert count == 2
    with out_path.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2
    assert {row["status"] for row in rows} == {"approved", "edited"}
