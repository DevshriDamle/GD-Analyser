#!/usr/bin/env python3
import sys
import os
sys.path.append('backend')

from backend.transcription import transcribe_participant_audio, warmup_transcription
from backend.audio_processing import preprocess_and_diarize
from backend.analysis import analyze_individual, analyze_group
from backend.report_generator import generate_individual_pdf

def test_transcription():
    print("Testing transcription...")
    try:
        warmup_transcription()
        print("✓ Transcription warmup successful")

        # Test with a small audio file if available
        test_file = "backend/uploads/test.wav"
        if os.path.exists(test_file):
            print(f"Testing transcription on {test_file}")
            segments = transcribe_participant_audio(test_file)
            print(f"✓ Transcription returned {len(segments)} segments")
            if segments:
                print(f"Sample segment: {segments[0]}")
        else:
            print("⚠ Test audio file not found")
    except Exception as e:
        print(f"✗ Transcription failed: {e}")

def test_analysis():
    print("\nTesting analysis...")
    try:
        # Test with dummy data
        dummy_transcript = [
            {'start': 0.0, 'end': 5.0, 'text': 'Hello, this is a test discussion.'},
            {'start': 5.0, 'end': 10.0, 'text': 'I think this topic is very important.'}
        ]
        result = analyze_individual("Test Topic", "Speaker 1", dummy_transcript)
        print("✓ Individual analysis successful")
        print(f"Analysis keys: {list(result.keys())}")

        # Test group analysis
        transcripts = [
            {'speaker': 'Speaker 1', 'transcript': dummy_transcript},
            {'speaker': 'Speaker 2', 'transcript': dummy_transcript}
        ]
        group_result = analyze_group("Test Topic", transcripts)
        print("✓ Group analysis successful")
        print(f"Group analysis keys: {list(group_result.keys())}")

    except Exception as e:
        print(f"✗ Analysis failed: {e}")

def test_report_generation():
    print("\nTesting report generation...")
    try:
        dummy_analysis = {
            'topic': 'Test Topic',
            'speaker': 'Speaker 1',
            'speaking_time_sec': 30.0,
            'scores': {'relevance': 8, 'contribution': 7, 'clarity': 8, 'teamwork': 7, 'leadership': 6, 'domain_depth': 7},
            'ideas_proposed': ['Test idea 1', 'Test idea 2'],
            'examples_evidence': ['Test evidence'],
            'strengths': ['Good communication'],
            'improvements': ['More participation'],
            'action_items': ['Practice more'],
            'hr_recommendation': 'Good candidate',
            'summary': 'Good performance overall'
        }

        filename = generate_individual_pdf("Test Speaker", dummy_analysis)
        print(f"✓ Report generated: {filename}")

        if os.path.exists(f"backend/reports/{filename}"):
            print("✓ Report file exists")
        else:
            print("✗ Report file not created")

    except Exception as e:
        print(f"✗ Report generation failed: {e}")

if __name__ == "__main__":
    test_transcription()
    test_analysis()
    test_report_generation()
    print("\nTest completed!")
