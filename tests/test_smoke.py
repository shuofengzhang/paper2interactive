from paper2interactive.schema import naive_structure_from_text


def test_naive_structure_basic():
    doc = naive_structure_from_text("Title\n\nAbstract\nA test paper.\n\n1 Introduction\nHello world")
    assert doc.title
    assert len(doc.sections) >= 1


def test_extracts_citations_and_key_points():
    text = (
        "A Good Paper Title\n\n"
        "Abstract\nWe present a method for retrieval.\n\n"
        "1 Introduction\n"
        "This section introduces the task and compares with prior work [1, 2]. "
        "It describes a practical pipeline with measurable gains.\n\n"
        "References\n"
        "[1] Baseline method\n"
        "[2] Evaluation protocol\n"
    )
    doc = naive_structure_from_text(text)
    section_with_citations = next(s for s in doc.sections if s.citations)

    assert section_with_citations.citations == [1, 2]
    assert len(section_with_citations.key_points) >= 1
