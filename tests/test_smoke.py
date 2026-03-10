from paper2interactive.schema import naive_structure_from_text


def test_naive_structure_basic():
    doc = naive_structure_from_text("Title\n\nAbstract\nA test paper.\n\n1 Introduction\nHello world")
    assert doc.title
    assert len(doc.sections) >= 1
