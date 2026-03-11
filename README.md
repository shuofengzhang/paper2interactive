# paper2interactive

Turn an academic **PDF** into an interactive website with:
- section navigation
- clickable citations
- source-grounded summaries
- lightweight "ask this paper" interactions

## Why
Academic PDFs are hard to navigate and verify quickly. This project converts a static paper into a structured, web-first representation so claims and citations are easier to inspect.

## Current status
Iteration v1 (interactive reading UX):
- ✅ PDF ingestion + canonical JSON generation
- ✅ section-aware interactive UI (search, citation filtering, source expand/collapse)
- ✅ local ranked "ask this paper" retrieval panel
- ✅ optional LLM enrichment via direct API calls

## Architecture
1. `ingest.py` extracts raw text from PDF.
2. `schema.py` builds/validates canonical paper JSON.
3. `llm.py` (optional) calls an OpenAI-compatible API to enrich summaries.
4. `render.py` converts JSON into static HTML.
5. `cli.py` wires everything into a command-line workflow.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .

# Minimal conversion (no LLM)
paper2interactive build --pdf ./example.pdf --out-dir ./build

# With LLM enrichment
export P2I_LLM_API_KEY="..."
export P2I_LLM_MODEL="gpt-4.1-mini"
paper2interactive build --pdf ./example.pdf --out-dir ./build --use-llm
```

Output:
- `build/paper.json` (canonical structure)
- `build/index.html` (interactive website)

## LLM API configuration
This project calls OpenAI-compatible chat APIs directly.

Environment variables:
- `P2I_LLM_API_KEY` (required for `--use-llm`)
- `P2I_LLM_BASE_URL` (default: `https://api.openai.com/v1`)
- `P2I_LLM_MODEL` (default: `gpt-4.1-mini`)

## Roadmap (toward production grade)
- Better citation parser + DOI resolver + external metadata hydration
- figure/table extraction and semantic cross-linking to claims
- robust claim-to-evidence grounding with confidence/trace metadata
- multi-paper citation graph mode
- server-side search index + incremental rendering for very large corpora
- observability, accessibility audits, and hardened security defaults (CSP, sanitization, SLOs)

## License
MIT
