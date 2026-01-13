import os
import uuid
from pathlib import Path
from typing import List, Dict, Any

import aiofiles
from fastapi import FastAPI, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from audio_processing import preprocess_and_diarize
from transcription import transcribe_participant_audio, warmup_transcription
from analysis import analyze_individual, analyze_group
from report_generator import generate_individual_pdf, generate_group_pdf


load_dotenv()

APP_DIR = Path(__file__).parent
UPLOAD_DIR = APP_DIR / 'uploads'
REPORTS_DIR = APP_DIR / 'reports'
UPLOAD_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

app = FastAPI(title='GD Analyzer API')

# CORS (open during local development to avoid origin mismatch issues)
frontend_origin = os.getenv('FRONTEND_ORIGIN')
allow_origins = ['*'] if not frontend_origin else [frontend_origin]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=False,
    allow_methods=['*'],
    allow_headers=['*'],
)


class ProcessPayload(BaseModel):
    files: List[str]
    topic: str = 'General'
    expected_speakers: int = 2


@app.get('/')
def root() -> Dict[str, str]:
    return {'status': 'ok'}


@app.post('/warmup')
def warmup() -> Dict[str, Any]:
    try:
        warmup_transcription()
        return {'status': 'ready'}
    except Exception as e:
        return JSONResponse({'error': 'warmup_failed', 'detail': str(e)}, status_code=500)


@app.get('/warmup')
def warmup_get() -> Dict[str, Any]:
    try:
        warmup_transcription()
        return {'status': 'ready'}
    except Exception as e:
        return JSONResponse({'error': 'warmup_failed', 'detail': str(e)}, status_code=500)


@app.post('/upload_audio')
async def upload_audio(files: List[UploadFile] = File(...)) -> Dict[str, Any]:
    try:
        saved: List[str] = []
        for f in files:
            file_id = uuid.uuid4().hex
            ext = Path(f.filename).suffix or '.wav'
            dest = UPLOAD_DIR / f"{file_id}{ext}"
            async with aiofiles.open(dest, 'wb') as out_file:
                content = await f.read()
                await out_file.write(content)
            saved.append(str(dest))
        return {'files': saved}
    except Exception as e:
        return JSONResponse({'error': 'upload_failed', 'detail': str(e)}, status_code=400)


def _validate_and_deduplicate_transcripts(transcripts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Validate and deduplicate transcripts to ensure unique speakers."""
    if not transcripts:
        return []
    
    # Group transcripts by speaker
    speaker_groups = {}
    for transcript in transcripts:
        speaker = transcript['speaker']
        if speaker not in speaker_groups:
            speaker_groups[speaker] = []
        speaker_groups[speaker].append(transcript)
    
    # Merge transcripts for each speaker
    validated = []
    for speaker, speaker_transcripts in speaker_groups.items():
        if len(speaker_transcripts) == 1:
            validated.append(speaker_transcripts[0])
        else:
            # Merge multiple transcripts for the same speaker
            merged_transcript = []
            for transcript in speaker_transcripts:
                merged_transcript.extend(transcript['transcript'])
            
            # Sort by start time and remove duplicates
            merged_transcript.sort(key=lambda x: x.get('start', 0.0))
            
            # Remove duplicate segments (same text and similar timing)
            unique_segments = []
            for segment in merged_transcript:
                is_duplicate = False
                for existing in unique_segments:
                    if (existing.get('text', '').strip() == segment.get('text', '').strip() and
                        abs(existing.get('start', 0) - segment.get('start', 0)) < 1.0):
                        is_duplicate = True
                        break
                if not is_duplicate:
                    unique_segments.append(segment)
            
            validated.append({
                'speaker': speaker,
                'transcript': unique_segments
            })
    
    return validated


def _generate_reports_sync(analyses: List[Dict[str, Any]], group: Dict[str, Any]) -> Dict[str, Any]:
    report_paths: List[str] = []
    for a in analyses:
        path = generate_individual_pdf(a['speaker'], a['analysis'])
        report_paths.append(path)
    group_path = generate_group_pdf(group)
    return {'individual': report_paths, 'group': group_path}


@app.post('/process')
async def process_audio(payload: ProcessPayload, background_tasks: BackgroundTasks, timeout: int = 1200):  # 20 minutes timeout
    try:
        files = payload.files or []
        topic = payload.topic or 'General'

        # 1. Preprocess / diarize
        print(f"Processing files: {files}")
        participants = preprocess_and_diarize(files, expected_speakers=payload.expected_speakers)
        print(f"Participants after diarization: {participants}")

        # 2. Transcribe each participant
        transcripts: List[Dict[str, Any]] = []
        # Transcribe and attribute segments to speakers
        for p in participants:
            if 'segments' in p:
                # Single file with diarized segments
                speaker_segments = p['segments']
                # Transcribe the full audio first
                full_segments = transcribe_participant_audio(p['audio_path'])
                
                # Improved speaker-transcript mapping with validation
                speaker_transcripts = {}
                for speaker_id in set(seg['speaker_id'] for seg in speaker_segments):
                    speaker_transcripts[speaker_id] = []
                
                # Sort transcript segments by start time
                full_segments.sort(key=lambda x: x.get('start', 0.0))
                
                # Create speaker timeline for better mapping
                speaker_timeline = []
                for seg in speaker_segments:
                    speaker_timeline.append({
                        'speaker_id': seg['speaker_id'],
                        'start': seg['start'],
                        'end': seg['end'],
                        'duration': seg['end'] - seg['start']
                    })
                speaker_timeline.sort(key=lambda x: x['start'])
                
                for transcript_seg in full_segments:
                    transcript_start = transcript_seg.get('start', 0.0)
                    transcript_end = transcript_seg.get('end', 0.0)
                    transcript_duration = transcript_end - transcript_start
                    
                    # Find best speaker using improved algorithm
                    best_speaker = None
                    best_score = -1
                    
                    for seg in speaker_timeline:
                        seg_start = seg['start']
                        seg_end = seg['end']
                        
                        # Calculate overlap percentage
                        overlap_start = max(transcript_start, seg_start)
                        overlap_end = min(transcript_end, seg_end)
                        overlap_duration = max(0, overlap_end - overlap_start)
                        
                        if overlap_duration > 0:
                            # Calculate overlap score considering both duration and percentage
                            overlap_percentage = overlap_duration / transcript_duration
                            speaker_contribution = overlap_duration / (seg_end - seg_start)
                            
                            # Combined score: overlap percentage + speaker contribution + duration bonus
                            score = (overlap_percentage * 0.4 + 
                                   speaker_contribution * 0.4 + 
                                   min(overlap_duration, 2.0) * 0.2)  # Bonus for longer overlaps
                            
                            if score > best_score:
                                best_score = score
                                best_speaker = seg['speaker_id']
                    
                    # Only assign if we have a good match (score > 0.3)
                    if best_speaker and best_score > 0.3:
                        speaker_transcripts[best_speaker].append(transcript_seg)
                    else:
                        # Fallback: find closest speaker by time distance
                        closest_speaker = None
                        min_distance = float('inf')
                        
                        for seg in speaker_timeline:
                            seg_mid = (seg['start'] + seg['end']) / 2.0
                            transcript_mid = (transcript_start + transcript_end) / 2.0
                            distance = abs(seg_mid - transcript_mid)
                            
                            if distance < min_distance:
                                min_distance = distance
                                closest_speaker = seg['speaker_id']
                        
                        if closest_speaker and min_distance < 5.0:  # Within 5 seconds
                            speaker_transcripts[closest_speaker].append(transcript_seg)
                
                # Add all speaker transcripts
                for speaker_id, transcript_segs in speaker_transcripts.items():
                    if transcript_segs:  # Only add if there are segments
                        transcripts.append({'speaker': speaker_id, 'transcript': transcript_segs})
            else:
                # Multiple files or single file without segments
                t = transcribe_participant_audio(p['audio_path'])
                transcripts.append({'speaker': p['speaker_id'], 'transcript': t})

        # 3. Validate and deduplicate transcripts
        validated_transcripts = _validate_and_deduplicate_transcripts(transcripts)
        
        # 4. Collect all unique speakers from diarization
        all_speakers = set()
        for p in participants:
            if 'segments' in p:
                for seg in p['segments']:
                    all_speakers.add(seg['speaker_id'])
            else:
                all_speakers.add(p['speaker_id'])

        # 5. Analyze individual - ensure analysis for all speakers
        analyses: List[Dict[str, Any]] = []
        speaker_transcripts = {t['speaker']: t for t in validated_transcripts}

        print(f"Starting individual analysis for {len(all_speakers)} speakers...")
        for speaker in sorted(all_speakers):
            print(f"Analyzing speaker: {speaker}")
            try:
                if speaker in speaker_transcripts:
                    # Speaker has transcript segments
                    t = speaker_transcripts[speaker]
                    a = analyze_individual(topic, t['speaker'], t['transcript'])
                    print(f"✓ Analysis completed for {speaker} (has transcript)")
                else:
                    # Speaker detected but no transcript mapped - use fallback analysis
                    a = {
                        'topic': topic,
                        'speaker': speaker,
                        'speaking_time_sec': 0.0,
                        'scores': {
                            'relevance': 0,
                            'contribution': 0,
                            'clarity': 0,
                            'teamwork': 0,
                            'leadership': 0,
                            'domain_depth': 0
                        },
                        'ideas_proposed': [],
                        'examples_evidence': [],
                        'strengths': ['Speaker was present but did not contribute verbally'],
                        'improvements': ['Increase participation in group discussions'],
                        'action_items': ['Practice active listening and contribution'],
                        'hr_recommendation': f'{speaker} was present but did not speak. Consider follow-up interview.',
                        'summary': f'{speaker} participated in the discussion but did not contribute verbally.'
                    }
                    print(f"⚠️  Using fallback analysis for {speaker} (no transcript)")
                analyses.append({'speaker': speaker, 'analysis': a})
            except Exception as e:
                print(f"❌ Failed to analyze {speaker}: {str(e)}")
                # For failed analysis, create a minimal fallback entry
                a = {
                    'topic': topic,
                    'speaker': speaker,
                    'speaking_time_sec': 0.0,
                    'scores': {
                        'relevance': 0,
                        'contribution': 0,
                        'clarity': 0,
                        'teamwork': 0,
                        'leadership': 0,
                        'domain_depth': 0
                    },
                    'ideas_proposed': [],
                    'examples_evidence': [],
                    'strengths': ['Analysis failed due to API issues'],
                    'improvements': ['Unable to analyze performance'],
                    'action_items': ['Retry analysis when API is available'],
                    'hr_recommendation': f'Analysis failed for {speaker}. Manual review recommended.',
                    'summary': f'Unable to analyze {speaker} due to API failure: {str(e)}'
                }
                analyses.append({'speaker': speaker, 'analysis': a})

        # 5. Group analysis
        try:
            group = analyze_group(topic, validated_transcripts)
            print("✓ Group analysis completed successfully")
        except Exception as e:
            print(f"❌ Group analysis failed: {str(e)}")
            # Create fallback group analysis
            group = {
                'topic': topic,
                'key_themes': ['Unable to analyze due to API issues'],
                'discussion_flow': 'Analysis failed',
                'leadership': [],
                'subject_matter_experts': [],
                'participation_summary': [],
                'most_active': 'Unknown',
                'collaboration_score': 0,
                'conflicts': ['Analysis unavailable'],
                'actionable_feedback': ['Retry when API is available'],
                'hr_recommendations': ['Manual review recommended due to analysis failure'],
                'summary': f'Group analysis failed due to API issues: {str(e)}'
            }

        # 6. Generate reports synchronously
        report_paths = _generate_reports_sync(analyses, group)

        result: Dict[str, Any] = {
            'transcripts': validated_transcripts,
            'analyses': analyses,
            'group': group,
            'reports': report_paths,
        }

        return result
    except Exception as e:
        return JSONResponse({'error': 'processing_failed', 'detail': str(e)}, status_code=400)


@app.get('/report/{filename}')
def download_report(filename: str):
    path = REPORTS_DIR / filename
    if path.exists():
        return FileResponse(path, media_type='application/pdf', filename=filename)
    return JSONResponse({'error': 'not found'}, status_code=404)


if __name__ == '__main__':
    import uvicorn
    uvicorn.run('app:app', host=os.getenv('BACKEND_HOST', '0.0.0.0'), port=int(os.getenv('BACKEND_PORT', '8000')), reload=True)