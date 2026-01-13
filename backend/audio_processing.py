import os
import subprocess
import shutil
from pathlib import Path
from typing import List, Dict

import webrtcvad
import wave
from speaker_diarization import diarize_audio


def _read_wave(path: str):
    with wave.open(path, 'rb') as wf:
        num_channels = wf.getnchannels()
        assert num_channels == 1, 'Audio must be mono for VAD'
        sample_width = wf.getsampwidth()
        assert sample_width == 2, '16-bit PCM required'
        sample_rate = wf.getframerate()
        assert sample_rate in (8000, 16000, 32000, 48000)
        pcm_data = wf.readframes(wf.getnframes())
        return pcm_data, sample_rate


def _detect_speech_regions_mono_wav(path: str, aggressiveness: int = 2, frame_ms: int = 30):
    pcm_data, sample_rate = _read_wave(path)
    vad = webrtcvad.Vad(aggressiveness)
    frame_bytes = int(sample_rate * (frame_ms / 1000.0) * 2)
    regions = []
    idx = 0
    start = None
    t = 0.0
    frame_sec = frame_ms / 1000.0
    while idx + frame_bytes <= len(pcm_data):
        frame = pcm_data[idx: idx + frame_bytes]
        is_speech = vad.is_speech(frame, sample_rate)
        if is_speech and start is None:
            start = t
        if not is_speech and start is not None:
            regions.append((start, t))
            start = None
        idx += frame_bytes
        t += frame_sec
    if start is not None:
        regions.append((start, t))
    return regions


def detect_speech_regions(audio_path: str, aggressiveness: int = 2) -> List[Dict[str, float]]:
    regions = _detect_speech_regions_mono_wav(audio_path, aggressiveness=aggressiveness)
    # merge very close regions (gap < 0.2s)
    merged: List[Dict[str, float]] = []
    for s, e in regions:
        if not merged:
            merged.append({'start': s, 'end': e})
            continue
        prev = merged[-1]
        if s - prev['end'] < 0.2:
            prev['end'] = max(prev['end'], e)
        else:
            merged.append({'start': s, 'end': e})
    return merged


def assign_regions_to_speakers(regions: List[Dict[str, float]], expected_speakers: int = 2, pause_threshold: float = 1.0) -> List[Dict[str, float]]:
    if not regions:
        return []
    assigned: List[Dict[str, float]] = []
    current_speaker_index = 0
    last_end = regions[0]['start']
    for r in regions:
        gap = r['start'] - last_end
        if gap > pause_threshold:
            current_speaker_index = (current_speaker_index + 1) % max(1, expected_speakers)
        speaker_id = f"spk{current_speaker_index + 1}"
        assigned.append({'start': r['start'], 'end': r['end'], 'speaker_id': speaker_id})
        last_end = r['end']
    return assigned


def preprocess_and_diarize(file_paths: List[str], expected_speakers: int = 2) -> List[Dict[str, str]]:
    """
    Return participant audio metadata with proper speaker diarization.
    For single-file input, uses advanced clustering-based diarization.
    For multiple files, treats each as a separate speaker.
    """
    out: List[Dict[str, str]] = []
    if not file_paths:
        return out

    # Always normalize inputs to mono 16k WAV first
    norm_paths: List[str] = []
    for src in file_paths:
        norm_paths.append(_ensure_mono16k_wav(src))

    if len(norm_paths) == 1:
        # Use advanced diarization for single file
        src = Path(norm_paths[0])
        try:
            speaker_segments = diarize_audio(str(src), min_speakers=expected_speakers, max_speakers=expected_speakers + 2)
            
            if not speaker_segments:
                # Fallback to single speaker
                out.append({"speaker_id": "Speaker 1", "audio_path": str(src)})
                return out
            
            # Get unique speakers and their segments
            unique_speakers = {}
            for seg in speaker_segments:
                speaker_id = seg['speaker_id']
                if speaker_id not in unique_speakers:
                    unique_speakers[speaker_id] = []
                unique_speakers[speaker_id].append(seg)
            
            # Create speaker metadata with segment information
            for speaker_id, segments in unique_speakers.items():
                out.append({
                    "speaker_id": speaker_id,
                    "audio_path": str(src),
                    "segments": segments
                })
            
            return out
            
        except Exception as e:
            print(f"Diarization failed: {e}, falling back to single speaker")
            out.append({"speaker_id": "Speaker 1", "audio_path": str(src)})
            return out

    # Multiple files => each file is a distinct speaker
    for i, f in enumerate(norm_paths, start=1):
        out.append({"speaker_id": f"Speaker {i}", "audio_path": f})
    return out


def _ensure_mono16k_wav(src_path: str) -> str:
    """Convert arbitrary audio to mono 16k PCM WAV if needed using ffmpeg when available.
    Returns the path to a normalized WAV within the same directory.
    Raises ValueError if conversion is impossible and original is not valid mono 16-bit WAV.
    """
    src = Path(src_path)
    # If already proper WAV, return as-is
    try:
        with wave.open(str(src), 'rb') as wf:
            if wf.getnchannels() == 1 and wf.getsampwidth() == 2 and wf.getframerate() == 16000:
                return str(src)
    except Exception:
        pass

    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        # Try to validate again and raise if not supported format
        try:
            with wave.open(str(src), 'rb') as wf:
                if wf.getnchannels() == 1 and wf.getsampwidth() == 2:
                    # Accept existing sample rate; Vosk can run but 16k recommended
                    return str(src)
        except Exception:
            pass
        raise ValueError('ffmpeg not found and audio is not mono 16-bit WAV. Please install ffmpeg or upload mono 16-bit WAV.')

    dst = src.with_suffix('.mono16k.wav')
    cmd = [
        ffmpeg,
        '-y',
        '-i', str(src),
        '-ac', '1',
        '-ar', '16000',
        '-acodec', 'pcm_s16le',
        '-f', 'wav',
        str(dst)
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0 or not dst.exists():
        raise ValueError(f'ffmpeg failed to convert audio: {res.stderr.decode("utf-8", errors="ignore")[:300]}')
    return str(dst)
