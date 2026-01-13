import os
import json
import zipfile
from typing import List, Dict, Optional
from pathlib import Path

import wave
import contextlib
import urllib.request

from vosk import Model, KaldiRecognizer


_MODEL_DIR = Path(__file__).parent / 'models'
_MODEL_DIR.mkdir(exist_ok=True)
_MODEL_NAME = os.getenv('VOSK_MODEL_NAME', 'vosk-model-small-en-us-0.15')
_MODEL_URL = os.getenv('VOSK_MODEL_URL', f'https://alphacephei.com/vosk/models/{_MODEL_NAME}.zip')
_VOSK_MODEL: Optional[Model] = None

def _ensure_vosk_model() -> Path:
    model_path = _MODEL_DIR / _MODEL_NAME
    if model_path.exists():
        return model_path
    zip_path = _MODEL_DIR / f'{_MODEL_NAME}.zip'
    try:
        urllib.request.urlretrieve(_MODEL_URL, zip_path)
        with zipfile.ZipFile(zip_path, 'r') as zf:
            zf.extractall(_MODEL_DIR)
    except Exception as e:
        raise RuntimeError(f'Failed to download or extract Vosk model: {e}')
    finally:
        if zip_path.exists():
            try:
                zip_path.unlink()
            except Exception:
                pass
    return model_path


def _load_model() -> Model:
    global _VOSK_MODEL
    if _VOSK_MODEL is not None:
        return _VOSK_MODEL
    model_dir = _ensure_vosk_model()
    _VOSK_MODEL = Model(str(model_dir))
    return _VOSK_MODEL


def warmup_transcription() -> bool:
    _load_model()
    return True


def _open_wav_mono_16k(path: str):
    wf = wave.open(path, 'rb')
    if wf.getnchannels() != 1 or wf.getsampwidth() != 2:
        wf.close()
        raise ValueError('Audio must be mono 16-bit PCM WAV for Vosk')
    return wf


def transcribe_participant_audio(audio_path: str) -> List[Dict]:
    """Offline CPU transcription using Vosk small English model.
    Returns list of segments with start, end, text.
    """
    model = _load_model()

    wf = _open_wav_mono_16k(audio_path)
    with contextlib.closing(wf):
        rec = KaldiRecognizer(model, wf.getframerate())
        rec.SetWords(True)
        segments: List[Dict] = []
        buffer = wf.readframes(4000)
        while buffer:
            if rec.AcceptWaveform(buffer):
                j = json.loads(rec.Result())
                if j.get('text') and j['text'].strip():
                    words = j.get('result', [])
                    if words:
                        start = words[0].get('start', 0.0)
                        end = words[-1].get('end', 0.0)
                    else:
                        start = end = 0.0
                    segments.append({'start': start, 'end': end, 'text': j['text'].strip()})
            buffer = wf.readframes(4000)
        # final bits
        j = json.loads(rec.FinalResult())
        if j.get('text') and j['text'].strip():
            words = j.get('result', [])
            if words:
                start = words[0].get('start', 0.0)
                end = words[-1].get('end', 0.0)
            else:
                start = end = 0.0
            segments.append({'start': start, 'end': end, 'text': j['text'].strip()})
        return segments