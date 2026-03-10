from __future__ import annotations

from dataclasses import dataclass, asdict
import re


@dataclass
class Section:
    id: str
    heading: str
    body: str
    summary: str


@dataclass
class PaperDoc:
    title: str
    abstract: str
    sections: list[Section]
    references: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def _first_nonempty(lines: list[str], fallback: str) -> str:
    for line in lines:
        if line.strip():
            return line.strip()
    return fallback


def _split_references(text: str) -> tuple[str, list[str]]:
    markers = ["\nReferences\n", "\nREFERENCES\n", "\nBibliography\n"]
    for m in markers:
        if m in text:
            body, refs = text.split(m, 1)
            refs_list = [r.strip() for r in re.split(r"\n\s*\[?\d+\]?\.?\s+", refs) if r.strip()]
            return body.strip(), refs_list
    return text.strip(), []


def naive_structure_from_text(full_text: str) -> PaperDoc:
    lines = [x.strip() for x in full_text.splitlines()]
    title = _first_nonempty(lines[:20], "Untitled Paper")

    abstract_match = re.search(r"(?is)\babstract\b(.*?)(\n\s*\n|\b1\.?\s+introduction\b)", full_text)
    abstract = abstract_match.group(1).strip()[:1200] if abstract_match else ""

    body, references = _split_references(full_text)

    raw_sections = re.split(r"\n(?=(?:\d+\.?\s+[A-Z][^\n]{2,80}))", body)
    sections: list[Section] = []
    for idx, chunk in enumerate(raw_sections, 1):
        chunk = chunk.strip()
        if not chunk:
            continue
        first_line = chunk.splitlines()[0][:120]
        heading = first_line if len(first_line.split()) < 14 else f"Section {idx}"
        summary = " ".join(chunk.split())[:260]
        sections.append(Section(id=f"sec-{idx}", heading=heading, body=chunk[:10000], summary=summary))

    if not sections:
        sections = [Section(id="sec-1", heading="Main", body=body[:50000], summary=body[:260])]

    return PaperDoc(title=title, abstract=abstract, sections=sections, references=references)
