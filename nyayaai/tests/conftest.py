import pytest
import os
import sys
from pathlib import Path
from PIL import Image

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app import create_app
from config import Config

@pytest.fixture(scope="session")
def app():
    app = create_app(Config)
    app.config['TESTING'] = True
    return app

@pytest.fixture(scope="session")
def client(app):
    return app.test_client()

@pytest.fixture(scope="session")
def sample_image(tmp_path_factory):
    fn = tmp_path_factory.mktemp("data") / "test_evidence.jpg"
    img = Image.new('RGB', (400, 300), color=(73, 109, 137))
    img.save(str(fn), 'JPEG')
    return str(fn)

@pytest.fixture(scope="session")
def sample_document(tmp_path_factory):
    fn = tmp_path_factory.mktemp("data") / "test_agreement.txt"
    with open(str(fn), 'w', encoding='utf-8') as f:
        f.write("RENT AGREEMENT\nThis agreement executed on 15 August 2026 at Meerut, Uttar Pradesh between Shri Pratyaksh Mittal and Respondent under Section 329 BNS 2023.")
    return str(fn)

@pytest.fixture(scope="session")
def sample_audio(tmp_path_factory):
    fn = tmp_path_factory.mktemp("data") / "test_audio.wav"
    import wave
    with wave.open(str(fn), 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(b'\x00\x00' * 16000) # 1 sec audio
    return str(fn)
