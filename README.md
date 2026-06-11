# B2B Outreach Agent

A small Python agent that automates the early stages of B2B sales outreach:

1. **Search** for prospects matching your target criteria.
2. **Research** each prospect's company.
3. **Draft** a personalized outreach email using Claude.
4. **Human review** every draft before anything is saved.
5. **Export** approved/edited drafts to a CSV.

Nothing is sent automatically — the output is a CSV of reviewed drafts you can
load into your email tool, CRM, or sequencing platform of choice.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set:

- `ANTHROPIC_API_KEY` — required, used for research summarization and drafting.
- `SEARCH_PROVIDER` — `mock` (default, no API key needed) or `tavily`.
- `TAVILY_API_KEY` — required if `SEARCH_PROVIDER=tavily`.

## Usage

```bash
python main.py --sender examples/sender_profile.json --criteria examples/target_criteria.json --output output/outreach.csv
```

- `--sender`: JSON describing your company and the person sending outreach
  (see `examples/sender_profile.json`).
- `--criteria`: JSON describing the prospects you're targeting (see
  `examples/target_criteria.json`).
- `--output`: where to write the final CSV of approved drafts (default
  `output/outreach.csv`).

During the run you'll be prompted for each draft:

- `a` — approve as-is
- `e` — edit the subject/body before saving
- `r` — regenerate the draft, optionally with feedback
- `s` — skip this prospect
- `q` — stop reviewing and save what's been approved so far

## Search providers

Prospect search is pluggable via `SearchProvider`
(`outreach_agent/search_providers/base.py`):

- **`MockSearchProvider`** (default) fabricates plausible prospects offline —
  useful for trying the pipeline end-to-end with no API keys.
- **`TavilySearchProvider`** uses the [Tavily](https://tavily.com) search API
  to find companies matching your criteria and gather research snippets.
  Tavily returns web search results, not structured contact data, so contact
  names/emails will often need enrichment from a dedicated data provider
  (e.g. Apollo, Clearbit, ZoomInfo, or a Sales Navigator export).

To add your own provider, implement `find_prospects` and `gather_snippets`
and wire it up in `main.py`'s `build_search_provider`.

## Project layout

```
outreach_agent/
  models.py             # CompanyProfile, TargetCriteria, Prospect, ResearchNotes, OutreachDraft
  config.py             # environment/config loading
  search_providers/     # pluggable prospect search + research data sources
  research.py           # summarizes raw research into talking points (Claude)
  drafting.py           # drafts/regenerates personalized emails (Claude)
  review.py             # interactive human review CLI
  csv_export.py         # writes approved drafts to CSV
  pipeline.py           # orchestrates the full flow
main.py                  # CLI entrypoint
examples/                # sample sender profile + target criteria
tests/                   # unit tests (no API keys required)
```

## Running tests

```bash
pip install pytest
pytest
```

## Responsible use

This tool drafts messages — it doesn't send them. Before using generated
drafts for real outreach, make sure your sending practices comply with
applicable laws (e.g. CAN-SPAM, GDPR, CASL) and your prospects' preferences,
including accurate sender identification, an unsubscribe/opt-out path, and
respecting do-not-contact requests.
