"""
Track Controller - Manages Audio Track Operations

This module provides a high-level interface for controlling audio tracks,
handling playback, loading, and effects processing.
"""

from typing import Optional, Dict, Any
from ..audio_engine import AudioEngine, AudioTrack


class TrackController:
    """Controller for managing audio tracks and their operations"""
    
    def __init__(self, audio_engine: AudioEngine):
        """Initialize the track controller"""
        self.audio_engine = audio_engine
        self.crossfader_position = 0.0
    
    def load_track(self, track_id: int, file_path: str) -> bool:
        """Load an audio file into the specified track"""
        return self.audio_engine.load_track(track_id, file_path)
    
    def play_track(self, track_id: int) -> bool:
        """Start playing the specified track"""
        return self.audio_engine.play_track(track_id)
    
    def stop_track(self, track_id: int) -> bool:
        """Stop playing the specified track"""
        return self.audio_engine.stop_track(track_id)
    
    def pause_track(self, track_id: int) -> bool:
        """Pause the specified track"""
        return self.audio_engine.pause_track(track_id)
    
    def resume_track(self, track_id: int) -> bool:
        """Resume the specified track"""
        return self.audio_engine.resume_track(track_id)
    
    def seek_track(self, track_id: int, position_seconds: float) -> bool:
        """Seek to a specific position in the track"""
        return self.audio_engine.seek_track(track_id, position_seconds)
    
    def set_track_position(self, track_id: int, position_normalized: float) -> bool:
        """Set track position using normalized value (0.0 to 1.0)"""
        if track_id in self.audio_engine.tracks:
            track = self.audio_engine.tracks[track_id]
            if track.is_loaded and track.duration > 0:
                position_seconds = position_normalized * track.duration
                return self.seek_track(track_id, position_seconds)
        return False
    
    def toggle_play_pause(self, track_id: int) -> bool:
        """Toggle play/pause for the specified track"""
        if track_id in self.audio_engine.tracks:
            track = self.audio_engine.tracks[track_id]
            if track.is_playing:
                # Track is currently playing, so pause it
                result = self.pause_track(track_id)
                print(f"Track {track_id} paused: {result}")
                return result
            else:
                # Track is not playing
                if track.is_loaded:
                    if track.position > 0:
                        # Track has been paused before, resume from position
                        result = self.resume_track(track_id)
                        print(f"Track {track_id} resumed: {result}")
                        return result
                    else:
                        # Track hasn't been played yet, start from beginning
                        result = self.play_track(track_id)
                        print(f"Track {track_id} started: {result}")
                        return result
                else:
                    print(f"Track {track_id} not loaded")
                    return False
        print(f"Track {track_id} not found")
        return False
    
    def is_playing(self, track_id: int) -> bool:
        """Check if a track is currently playing"""
        if track_id in self.audio_engine.tracks:
            return self.audio_engine.tracks[track_id].is_playing
        return False
    
    def is_loaded(self, track_id: int) -> bool:
        """Check if a track is loaded"""
        if track_id in self.audio_engine.tracks:
            return self.audio_engine.tracks[track_id].is_loaded
        return False
    
    def get_track_info(self, track_id: int) -> Optional[Dict[str, Any]]:
        """Get information about a track"""
        if track_id in self.audio_engine.tracks:
            track = self.audio_engine.tracks[track_id]
            return {
                'file_path': track.file_path,
                'duration': track.duration,
                'bpm': track.bpm,
                'position': track.position,
                'is_playing': track.is_playing,
                'is_loaded': track.is_loaded,
                'volume': track.volume
            }
        return None
    
    def set_track_volume(self, track_id: int, volume: float) -> bool:
        """Set volume for a specific track"""
        return self.audio_engine.set_track_volume(track_id, volume)
    
    def set_crossfader(self, position: float):
        """Set crossfader position"""
        self.crossfader_position = position
        self.audio_engine.set_crossfader(position)
    
    def get_crossfader_position(self) -> float:
        """Get current crossfader position"""
        return self.crossfader_position
    
    def set_eq(self, track_id: int, freq_band: str, gain: float) -> bool:
        """Set EQ for a specific frequency band"""
        return self.audio_engine.set_eq(track_id, freq_band, gain)
    
    def get_eq_settings(self, track_id: int) -> Optional[Dict[str, float]]:
        """Get EQ settings for a track"""
        if track_id in self.audio_engine.tracks:
            return self.audio_engine.tracks[track_id].eq_settings.copy()
        return None
    
    def sync_bpm(self):
        """Synchronize BPM between tracks"""
        self.audio_engine.sync_bpm()
    
    def get_master_bpm(self) -> float:
        """Get the master BPM"""
        return self.audio_engine.master_bpm
    
    def load_one_shot(self, name: str, file_path: str) -> bool:
        """Load a one-shot sample"""
        return self.audio_engine.load_one_shot(name, file_path)
    
    def play_one_shot(self, name: str) -> bool:
        """Play a one-shot sample"""
        return self.audio_engine.play_one_shot(name)
    
    def get_waveform_data(self, track_id: int):
        """Get waveform data for visualization"""
        return self.audio_engine.get_track_waveform(track_id)
    
    def toggle_vocal_mute(self, track_id: int) -> bool:
        """Toggle vocal muting for a track"""
        return self.audio_engine.toggle_voice_isolation(track_id)
    
    def set_vocal_mute(self, track_id: int, enabled: bool, mode: str = 'remove', strength: float = 0.8) -> bool:
        """Set vocal muting/isolation for a track"""
        return self.audio_engine.set_voice_isolation(track_id, enabled, mode, strength)
    
    def is_vocal_muted(self, track_id: int) -> bool:
        """Check if vocals are muted for a track"""
        if track_id in self.audio_engine.tracks:
            return self.audio_engine.tracks[track_id].voice_isolation.get('enabled', False)
        return False
    
    def update(self):
        """Update controller state"""
        # This could include position tracking, beat detection, etc.
        pass