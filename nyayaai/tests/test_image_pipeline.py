import os
import pytest
from pipelines.image.pipeline import ImagePipeline
from pipelines.image.validator import ImageValidator
from pipelines.image.metadata import ImageMetadataExtractor
from pipelines.image.manipulation import ImageManipulationDetector
from services.hash_service import HashService

def test_image_validation_valid(sample_image):
    val = ImageValidator.validate(sample_image)
    assert val["valid"] is True
    assert val["format"] == "JPEG"
    assert val["dimensions"]["width"] == 400

def test_image_validation_nonexistent():
    val = ImageValidator.validate("non_existent_image_12345.jpg")
    assert val["valid"] is False
    assert "does not exist" in val["error"]

def test_image_pipeline_execution(sample_image):
    complaint_data = {
        "description": "Property dispute photo taken in Meerut",
        "location": "Meerut, Uttar Pradesh"
    }
    result = ImagePipeline.process(sample_image, complaint_data=complaint_data)
    
    assert result["pipeline"] == "image_pipeline"
    assert result["status"] == "COMPLETED"
    assert result["integrity"]["hash_algorithm"] == "SHA-256"
    assert len(result["integrity"]["hash"]) == 64
    assert result["manipulation_risk"] in ("LOW", "MEDIUM", "HIGH")
    assert result["requires_human_review"] is True
    assert "disclaimer" in result["legal_disclaimer"].lower() or "requires" in result["legal_disclaimer"].lower()
