from __future__ import annotations

from dataclasses import dataclass, asdict, field
import re


@dataclass
class Section:
    id: str
    heading: str
    body: str
    summary: str
    key_points: list[str] = field(default_factory=list)
    citations: list[int] = field(default_factory=list)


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


def _extract_key_points(chunk: str, max_points: int = 3) -> list[str]:
    compact = " ".join(chunk.split())
    if not compact:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", compact)
    points: list[str] = []
    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) < 40:
            continue
        points.append(sentence[:220])
        if len(points) >= max_points:
            break

    return points


def _extract_citation_indices(text: str, max_reference_index: int) -> list[int]:
    citations: set[int] = set()
    for match in re.finditer(r"\[(\d+(?:\s*,\s*\d+)*)\]", text):
        values = [x.strip() for x in match.group(1).split(",") if x.strip()]
        for raw in values:
            try:
                ref_idx = int(raw)
            except ValueError:
                continue
            if 1 <= ref_idx <= max_reference_index:
                citations.add(ref_idx)
    return sorted(citations)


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
        key_points = _extract_key_points(chunk)
        citations = _extract_citation_indices(chunk, max_reference_index=len(references))
        sections.append(
            Section(
                id=f"sec-{idx}",
                heading=heading,
                body=chunk[:10000],
                summary=summary,
                key_points=key_points,
                citations=citations,
            )
        )

    if not sections:
        compact = body[:50000]
        sections = [
            Section(
                id="sec-1",
                heading="Main",
                body=compact,
                summary=compact[:260],
                key_points=_extract_key_points(compact),
                citations=_extract_citation_indices(compact, max_reference_index=len(references)),
            )
        ]

    return PaperDoc(title=title, abstract=abstract, sections=sections, references=references)
