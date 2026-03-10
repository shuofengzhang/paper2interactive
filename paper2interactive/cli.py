from __future__ import annotations

import argparse
import json
from pathlib import Path

from .ingest import extract_full_text
from .schema import naive_structure_from_text
from .llm import enrich_sections_with_llm
from .render import render_html


def cmd_build(args: argparse.Namespace) -> int:
    pdf_path = Path(args.pdf).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    text = extract_full_text(pdf_path)
    paper = naive_structure_from_text(text).to_dict()

    if args.use_llm:
        paper = enrich_sections_with_llm(paper)

    json_path = out_dir / "paper.json"
    html_path = out_dir / "index.html"
    json_path.write_text(json.dumps(paper, ensure_ascii=False, indent=2), encoding="utf-8")
    render_html(paper, html_path)

    print(f"Wrote: {json_path}")
    print(f"Wrote: {html_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Convert academic PDFs into interactive websites")
    sub = p.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="Build interactive output from a PDF")
    b.add_argument("--pdf", required=True, help="Input PDF path")
    b.add_argument("--out-dir", required=True, help="Output directory")
    b.add_argument("--use-llm", action="store_true", help="Enrich summaries with direct LLM API calls")
    b.set_defaults(func=cmd_build)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
