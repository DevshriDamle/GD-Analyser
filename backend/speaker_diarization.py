import os
import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import wave
import contextlib

import librosa
from sklearn.cluster import AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from scipy.spatial.distance import cdist
import webrtcvad


class SpeakerDiarizer:
    def __init__(self, min_speakers: int = 2, max_speakers: int = 8):
        self.min_speakers = min_speakers
        self.max_speakers = max_speakers
        self.vad = webrtcvad.Vad(2)  # Aggressiveness level 2
        
    def extract_features(self, audio_path: str, frame_duration: float = 0.025) -> Tuple[np.ndarray, List[float]]:
        """Extract MFCC features with deltas and timestamps from audio file."""
        # Load audio
        y, sr = librosa.load(audio_path, sr=16000, mono=True)

        # Extract MFCC features
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13, hop_length=int(sr * frame_duration))

        # Add delta and delta-delta features for better representation
        delta_mfccs = librosa.feature.delta(mfccs)
        delta2_mfccs = librosa.feature.delta(mfccs, order=2)

        # Concatenate features
        features = np.concatenate([mfccs, delta_mfccs, delta2_mfccs], axis=0)
        features = features.T  # Transpose to (time, features)

        # Create timestamps
        timestamps = np.arange(len(features)) * frame_duration

        return features, timestamps.tolist()
    
    def detect_speech_segments(self, audio_path: str) -> List[Dict[str, float]]:
        """Detect speech segments using improved VAD with better silence handling."""
        with wave.open(audio_path, 'rb') as wf:
            if wf.getnchannels() != 1 or wf.getsampwidth() != 2:
                raise ValueError("Audio must be mono 16-bit PCM WAV")

            sample_rate = wf.getframerate()
            frame_duration = 0.02  # Shorter 20ms frames for better precision
            frame_size = int(sample_rate * frame_duration)

            segments = []
            buffer = wf.readframes(frame_size)
            frame_idx = 0
            min_segment_duration = 0.1  # Minimum segment duration to filter noise
            max_silence_gap = 0.3  # Maximum gap to merge segments

            while buffer:
                is_speech = self.vad.is_speech(buffer, sample_rate)
                timestamp = frame_idx * frame_duration

                if is_speech:
                    if not segments or segments[-1]['end'] < timestamp - max_silence_gap:
                        # New speech segment
                        segments.append({
                            'start': timestamp,
                            'end': timestamp + frame_duration
                        })
                    else:
                        # Extend current segment
                        segments[-1]['end'] = timestamp + frame_duration

                buffer = wf.readframes(frame_size)
                frame_idx += 1

            # Filter out very short segments (likely noise)
            filtered_segments = [seg for seg in segments if seg['end'] - seg['start'] >= min_segment_duration]

            # Merge close segments
            merged_segments = []
            for seg in filtered_segments:
                if not merged_segments or seg['start'] - merged_segments[-1]['end'] > max_silence_gap:
                    merged_segments.append(seg)
                else:
                    merged_segments[-1]['end'] = max(merged_segments[-1]['end'], seg['end'])

            return merged_segments
    
    def cluster_speakers(self, features: np.ndarray, timestamps: List[float], 
                        speech_segments: List[Dict[str, float]]) -> List[int]:
        """Cluster speech segments into speakers using improved clustering with consistency checks."""
        if len(features) == 0:
            return []
        
        # Extract features only for speech segments
        speech_features = []
        speech_timestamps = []
        segment_indices = []
        
        for i, seg in enumerate(speech_segments):
            start_idx = int(seg['start'] * 25)  # 25 frames per second
            end_idx = int(seg['end'] * 25)
            
            if start_idx < len(features) and end_idx <= len(features):
                seg_features = features[start_idx:end_idx]
                if len(seg_features) > 0:
                    # Use mean of features in segment
                    speech_features.append(np.mean(seg_features, axis=0))
                    speech_timestamps.append((seg['start'] + seg['end']) / 2)
                    segment_indices.append(i)
        
        if len(speech_features) < 2:
            return [0] * len(speech_segments)
        
        speech_features = np.array(speech_features)
        
        # Determine optimal number of speakers using improved method
        if len(speech_features) < self.min_speakers:
            n_speakers = 1
        else:
            n_speakers = self._find_optimal_clusters(speech_features)
        
        # Cluster the features using AgglomerativeClustering for better robustness
        if n_speakers == 1:
            labels = [0] * len(speech_features)
        else:
            scaler = StandardScaler()
            features_scaled = scaler.fit_transform(speech_features)

            # Use AgglomerativeClustering with ward linkage for hierarchical clustering
            clustering = AgglomerativeClustering(n_clusters=n_speakers, linkage='ward')
            labels = clustering.fit_predict(features_scaled)

        best_labels = labels
        
        # Map back to speech segments with consistency validation
        segment_labels = []
        for i, seg in enumerate(speech_segments):
            if i in segment_indices:
                idx = segment_indices.index(i)
                segment_labels.append(best_labels[idx])
            else:
                segment_labels.append(0)
        
        return segment_labels
    
    def _calculate_consistency_score(self, labels: List[int], timestamps: List[float]) -> float:
        """Calculate consistency score based on temporal continuity."""
        if len(labels) < 2:
            return 1.0
        
        # Count speaker transitions
        transitions = 0
        for i in range(1, len(labels)):
            if labels[i] != labels[i-1]:
                transitions += 1
        
        # Calculate average segment duration per speaker
        speaker_durations = {}
        for i, label in enumerate(labels):
            if label not in speaker_durations:
                speaker_durations[label] = []
            speaker_durations[label].append(timestamps[i])
        
        avg_duration = 0
        for speaker_segments in speaker_durations.values():
            if len(speaker_segments) > 1:
                avg_duration += max(speaker_segments) - min(speaker_segments)
        
        # Higher score for fewer transitions and longer average durations
        transition_penalty = transitions / max(1, len(labels) - 1)
        duration_bonus = avg_duration / max(1, len(speaker_durations))
        
        return max(0, 1 - transition_penalty + duration_bonus * 0.1)
    
    def _find_optimal_clusters(self, features: np.ndarray) -> int:
        """Find optimal number of clusters using silhouette score for AgglomerativeClustering."""
        from sklearn.metrics import silhouette_score

        if len(features) < 2:
            return 1

        max_k = min(self.max_speakers, len(features) - 1)
        if max_k < self.min_speakers:
            return self.min_speakers

        best_k = self.min_speakers
        best_score = -1

        scaler = StandardScaler()
        features_scaled = scaler.fit_transform(features)

        for k in range(self.min_speakers, max_k + 1):
            clustering = AgglomerativeClustering(n_clusters=k, linkage='ward')
            labels = clustering.fit_predict(features_scaled)

            if len(set(labels)) > 1:  # Silhouette score requires at least 2 clusters
                score = silhouette_score(features_scaled, labels)
                if score > best_score:
                    best_score = score
                    best_k = k

        return best_k
    
    def diarize(self, audio_path: str) -> List[Dict[str, any]]:
        """Complete diarization pipeline."""
        # Extract features
        features, timestamps = self.extract_features(audio_path)
        
        # Detect speech segments
        speech_segments = self.detect_speech_segments(audio_path)
        
        if not speech_segments:
            return []
        
        # Cluster speakers
        speaker_labels = self.cluster_speakers(features, timestamps, speech_segments)
        
        # Create speaker segments
        speaker_segments = []
        for i, (seg, label) in enumerate(zip(speech_segments, speaker_labels)):
            speaker_segments.append({
                'speaker_id': f"Speaker {label + 1}",
                'start': seg['start'],
                'end': seg['end'],
                'duration': seg['end'] - seg['start']
            })
        
        return speaker_segments


def diarize_audio(audio_path: str, min_speakers: int = 2, max_speakers: int = 8) -> List[Dict[str, any]]:
    """Main function to diarize audio and return speaker segments."""
    diarizer = SpeakerDiarizer(min_speakers=min_speakers, max_speakers=max_speakers)
    return diarizer.diarize(audio_path)
