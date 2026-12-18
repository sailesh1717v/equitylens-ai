import pytest
from generation import answer_generator

def test_empty_question():
    with pytest.raises(ValueError):
        answer_generator.generate_answer("", [])

def test_no_retrieved_documents():
    result = answer_generator.generate_answer(
        "What was operating profit?",
        []
    )

    assert "Insufficient evidence" in result

def test_documents_without_text(monkeypatch):
    monkeypatch.setattr(
        answer_generator,
        "build_context",
        lambda documents: ""
    )

    result = answer_generator.generate_answer(
        "What was operating profit?",
        [{"text": "", "metadata": {}}]
    )

    assert "no usable text" in result

def test_documents_without_source_metadata(monkeypatch):
    monkeypatch.setattr(
        answer_generator,
        "build_context",
        lambda documents: "Operating profit was 9353 crore."
    )

    result = answer_generator.generate_answer(
        "What was operating profit?",
        [{"text": "Operating profit was 9353 crore.", "metadata": {}}]
    )

    assert "Insufficient evidence: No verifiable source references were found." in result

def test_successful_answer_generation(monkeypatch):
    monkeypatch.setattr(
        answer_generator,
        "build_context",
        lambda documents: "Operating profit was 9353 crore."
    )

    monkeypatch.setattr(
        answer_generator,
        "generate_response",
        lambda **kwargs: "Operating profit was ₹9,353 crore."
    )

    documents = [{
        "text": "Operating profit was 9353 crore.",
        "metadata": {
            "company": "Infosys Limited",
            "financial_year": "FY2025",
            "document_name": "infosys_report.pdf",
            "page_number": 3
        }
    }]

    result = answer_generator.generate_answer(
        "What was operating profit?",
        documents
    )

    assert "₹9,353 crore" in result
    assert "infosys_report.pdf" in result
    assert "page 3" in result

def test_empty_llm_response(monkeypatch):
    monkeypatch.setattr(
        answer_generator,
        "build_context",
        lambda documents: "Some financial evidence."
    )

    monkeypatch.setattr(
        answer_generator,
        "generate_response",
        lambda **kwargs: ""
    )

    documents = [{
        "text": "Some financial evidence.",
        "metadata": {
            "document_name": "report.pdf",
            "page_number": 1
        }
    }]

    with pytest.raises(RuntimeError):
        answer_generator.generate_answer(
            "What is the financial result?",
            documents
        )
    

def test_insufficient_evidence_does_not_include_sources(monkeypatch):
    monkeypatch.setattr(
        answer_generator,
        "build_context",
        lambda documents: "Historical financial data only."
    )

    monkeypatch.setattr(
        answer_generator,
        "generate_response",
        lambda **kwargs: (
            "INSUFFICIENT_EVIDENCE\n"
            "The available documents do not contain "
            "Infosys net profit for Q2 FY2027."
        )
    )

    documents = [{
        "text": "Historical financial data only.",
        "metadata": {
            "document_name": "infosys_report.pdf",
            "page_number": 3
        }
    }]

    result = answer_generator.generate_answer(
        "What was Infosys net profit in Q2 FY2027?",
        documents
    )

    assert "INSUFFICIENT_EVIDENCE" not in result
    assert "available documents do not contain" in result
    assert "No direct supporting sources available." in result
    assert "infosys_report.pdf" not in result

