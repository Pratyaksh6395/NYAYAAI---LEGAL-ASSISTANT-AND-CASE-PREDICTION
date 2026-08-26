import pytest
import os
from pipelines.video.pipeline import VideoPipeline
from pipelines.video.validator import VideoValidator
from pipelines.video.metadata import VideoMetadataExtractor
from pipelines.video.frame_analyzer import VideoFrameAnalyzer
from pipelines.video.timeline import VideoTimelineGenerator

@pytest.fixture(scope="session")
def sample_video(tmp_path_factory):
    fn = tmp_path_factory.mktemp("data") / "test_video.mp4"
    # Create valid MP4 header structure: ftyp isom
    with open(str(fn), 'wb') as f:
        f.write(b'\x00\x00\x00\x20ftypisom\x00\x00\x02\x00isomiso2avc1mp41')
        f.write(b'\x00\x00\x00\x08mdat' + b'\x00' * 5000)
    return str(fn)

def test_video_validation_valid(sample_video):
    val = VideoValidator.validate(sample_video)
    assert val["valid"] is True
    assert val["extension"] == "mp4"

def test_video_validation_nonexistent():
    val = VideoValidator.validate("non_existent_video_9999.mp4")
    assert val["valid"] is False
    assert "does not exist" in val["error"]

def test_video_metadata_extraction(sample_video):
    meta = VideoMetadataExtractor.extract(sample_video)
    assert meta["container_format"] == "MP4"
    assert meta["duration_seconds"] is not None

def test_video_frame_analyzer(sample_video):
    frames_res = VideoFrameAnalyzer.sample_and_analyze(sample_video, duration_seconds=15.0)
    assert frames_res["frames_analyzed"] >= 5
    assert len(frames_res["frame_samples"]) > 0

def test_video_timeline_generator():
    timeline = VideoTimelineGenerator.generate(duration_seconds=30.0, frames_info={})
    assert len(timeline) == 4
    assert timeline[0]["event_type"] == "VIDEO_START"
    assert timeline[-1]["event_type"] == "VIDEO_END"

def test_video_pipeline_execution(sample_video):
    complaint_data = {"description": "CCTV recording of incident at Begum Bridge Meerut"}
    res = VideoPipeline.process(sample_video, complaint_data=complaint_data)
    
    assert res["pipeline"] == "video_pipeline"
    assert res["status"] == "COMPLETED"
    assert res["integrity"]["hash_algorithm"] == "SHA-256"
    assert res["requires_human_review"] is True
    assert "audio_analysis_reference" in res
