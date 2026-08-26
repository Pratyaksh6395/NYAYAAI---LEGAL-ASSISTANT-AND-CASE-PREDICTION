import pytest
from pipelines.document.pipeline import DocumentPipeline
from pipelines.document.validator import DocumentValidator
from pipelines.document.extractor import DocumentTextExtractor
from pipelines.document.analyzer import DocumentEntityAnalyzer

def test_document_validation(sample_document):
    val = DocumentValidator.validate(sample_document)
    assert val["valid"] is True
    assert val["extension"] == "txt"

def test_document_entity_extraction(sample_document):
    text_data = DocumentTextExtractor.extract_text(sample_document)
    assert text_data["text_extracted"] is True
    
    analysis = DocumentEntityAnalyzer.analyze(text_data["content"])
    assert "Meerut" in analysis["locations"]
    assert any("Pratyaksh" in e for e in analysis["entities"])

def test_document_pipeline_execution(sample_document):
    complaint_data = {"description": "Property dispute in Meerut", "location": "Meerut, Uttar Pradesh"}
    res = DocumentPipeline.process(sample_document, complaint_data=complaint_data)
    
    assert res["pipeline"] == "document_pipeline"
    assert res["status"] == "COMPLETED"
    assert res["integrity"]["hash_algorithm"] == "SHA-256"
    assert res["relevance"] == "HIGH"
    assert res["requires_human_review"] is True
