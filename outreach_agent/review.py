from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from .drafting import DraftingAgent
from .models import CompanyProfile, OutreachDraft

console = Console()


def review_drafts(
    drafts: list[OutreachDraft],
    sender: CompanyProfile,
    drafting_agent: DraftingAgent,
) -> list[OutreachDraft]:
    """Walk the user through each draft, letting them approve, edit,
    regenerate, or skip before anything is saved."""
    reviewed: list[OutreachDraft] = []

    for i, draft in enumerate(drafts, start=1):
        while True:
            _print_draft(draft, i, len(drafts))
            choice = Prompt.ask(
                "[a]pprove / [e]dit / [r]egenerate / [s]kip / [q]uit",
                choices=["a", "e", "r", "s", "q"],
                default="a",
            )

            if choice == "a":
                draft.status = "approved"
                reviewed.append(draft)
                break
            elif choice == "e":
                _edit_draft(draft)
                draft.status = "edited"
                reviewed.append(draft)
                break
            elif choice == "r":
                feedback = Prompt.ask("Feedback for regeneration (optional)", default="")
                draft = drafting_agent.regenerate(sender, draft, feedback)
                continue
            elif choice == "s":
                draft.status = "skipped"
                break
            elif choice == "q":
                return reviewed

    return reviewed


def _print_draft(draft: OutreachDraft, index: int, total: int) -> None:
    console.print(
        Panel(
            f"[bold]To:[/bold] {draft.prospect.contact_name or '(unknown contact)'} "
            f"<{draft.prospect.contact_email or 'no email on file'}> "
            f"- {draft.prospect.company_name}\n\n"
            f"[bold]Subject:[/bold] {draft.subject}\n\n"
            f"{draft.body}\n\n"
            f"[dim]Research: {draft.research.summary}[/dim]",
            title=f"Draft {index}/{total}",
        )
    )


def _edit_draft(draft: OutreachDraft) -> None:
    draft.subject = Prompt.ask("New subject", default=draft.subject)
    console.print("Enter new body. Submit an empty line to finish (leave blank to keep current):")
    lines: list[str] = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)
    if lines:
        draft.body = "\n".join(lines)
