import pytest
from pipelines.audio.pipeline import AudioPipeline
from pipelines.audio.validator import AudioValidator
from pipelines.audio.metadata import AudioMetadataExtractor

def test_audio_validator_valid(sample_audio):
    val = AudioValidator.validate(sample_audio)
    assert val["valid"] is True
    assert val["extension"] == "wav"

def test_audio_metadata_extraction(sample_audio):
    meta = AudioMetadataExtractor.extract(sample_audio)
    assert meta["format"] == "WAV"
    assert meta["sample_rate_hz"] == 16000
    assert meta["channels"] == 1

def test_audio_pipeline_execution(sample_audio):
    complaint_data = {"description": "Loud noise complaint after midnight"}
    res = AudioPipeline.process(sample_audio, complaint_data=complaint_data)
    
    assert res["pipeline"] == "audio_pipeline"
    assert res["status"] == "COMPLETED"
    assert res["integrity"]["hash_algorithm"] == "SHA-256"
    assert res["transcription"]["transcript_available"] is True
    assert res["requires_human_review"] is True
