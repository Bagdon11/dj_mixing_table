"""
Audio Engine - Core Audio Processing Module

Handles audio playback, mixing, effects, and real-time audio processing
for the DJ mixing table application with real seeking capability.
"""

import pygame
import numpy as np
import librosa
import threading
import time
import os
from typing import Optional, Dict, Any, Tuple, List
from enum import Enum
from .custom_audio import CustomAudioPlayer

class AudioTrack:
    """Represents a single audio track with its properties and state"""
    
    def __init__(self, track_id: int):
        self.track_id = track_id
        self.file_path: Optional[str] = None
        self.audio_data: Optional[np.ndarray] = None  # Full audio data for analysis
        self.waveform_data: Optional[np.ndarray] = None  # For visualization
        self.sample_rate: int = 44100
        self.duration: float = 0.0
        self.bpm: float = 120.0
        self.position: float = 0.0  # Current playback position in seconds
        self.start_time: float = 0.0  # Time when playback started
        self.pause_time: float = 0.0  # Time when paused
        self.is_playing: bool = False
        self.is_paused: bool = False
        self.is_loaded: bool = False
        self.volume: float = 1.0
        self.tempo_ratio: float = 1.0
        
        # Custom audio player for real seeking
        self.custom_player: Optional[CustomAudioPlayer] = None
        
        # Pygame sound objects (for fallback and analysis)
        self.sound: Optional[pygame.mixer.Sound] = None
        self.channel: Optional[pygame.mixer.Channel] = None
        
        # EQ settings
        self.eq_settings = {
            'bass': 0.0,      # -20 to +20 dB
            'mid': 0.0,       # -20 to +20 dB
            'treble': 0.0,    # -20 to +20 dB
            'high': 0.0,      # -20 to +20 dB
            'low': 0.0        # -20 to +20 dB
        }
        
        # Voice isolation settings
        self.voice_isolation = {
            'enabled': False,     # Enable voice isolation
            'mode': 'remove',     # 'remove' = remove vocals, 'isolate' = isolate vocals only
            'strength': 0.8       # 0.0 to 1.0 - isolation strength
        }


class AudioEngine:
    """Core audio processing engine for the DJ mixer"""
    
    def __init__(self):
        """Initialize the audio engine"""
        # Audio settings
        self.sample_rate = 44100
        self.buffer_size = 1024  # Smaller buffer for better responsiveness
        self.channels = 2
        
        # Initialize pygame mixer optimized for real-time performance
        pygame.mixer.pre_init(
            frequency=self.sample_rate,
            size=-16,
            channels=self.channels,
            buffer=self.buffer_size
        )
        pygame.mixer.init()
        
        print("Audio engine initialized with custom audio player for real seeking")
        
        # Create audio tracks
        self.tracks: Dict[int, AudioTrack] = {
            1: AudioTrack(1),
            2: AudioTrack(2)
        }
        
        # Master settings
        self.master_volume = 1.0
        self.crossfader_position = 0.0  # -1.0 to 1.0 (left to right)
        
        # BPM sync settings
        self.sync_enabled = True
        self.master_bpm = 120.0
        
        # One-shot samples
        self.one_shots: Dict[str, pygame.mixer.Sound] = {}
        
        print("Audio Engine initialized")
    
    def load_track(self, track_id: int, file_path: str) -> bool:
        """Load an audio file into the specified track with custom audio player"""
        try:
            if track_id not in self.tracks:
                print(f"Invalid track ID: {track_id}")
                return False
            
            track = self.tracks[track_id]
            print(f"Loading track {track_id}: {file_path}")
            
            # Clean up any existing audio resources before loading new track
            if hasattr(track, 'custom_player') and track.custom_player:
                try:
                    track.custom_player.stop()
                    track.custom_player.cleanup()
                except:
                    pass
                track.custom_player = None
            
            # Stop any pygame channel that might be playing
            if hasattr(track, 'channel') and track.channel:
                try:
                    track.channel.stop()
                except:
                    pass
                track.channel = None
            
            # Reset track state
            track.is_playing = False
            track.is_paused = False
            track.position = 0.0
            
            # Initialize custom audio player
            track.custom_player = CustomAudioPlayer(sample_rate=self.sample_rate)
            
            # Load with custom audio player for real seeking
            if not track.custom_player.load_file(file_path):
                print(f"Custom audio player failed to load {file_path}")
                track.custom_player = None
                return False
            
            # Get duration from custom player
            track.duration = track.custom_player.get_duration()
            track.sample_rate = self.sample_rate
            track.file_path = file_path
            
            # Also load with pygame for waveform analysis (fallback)
            try:
                track.sound = pygame.mixer.Sound(file_path)
                print(f"Pygame fallback loaded: {track.duration:.2f}s")
            except Exception as e:
                print(f"Pygame fallback failed: {e}")
                track.sound = None
            
            # Load audio for analysis and waveform display (in background)
            try:
                # Load with reduced quality for faster processing
                audio_data, sr = librosa.load(file_path, sr=22050, mono=True, duration=30.0)
                # Further downsample for waveform display
                track.waveform_data = audio_data[::20] if len(audio_data) > 1000 else audio_data
                
                # Quick BPM detection on a short sample
                tempo, _ = librosa.beat.beat_track(y=audio_data[:sr*10], sr=sr)  # First 10 seconds only
                track.bpm = float(tempo) if tempo > 0 else 120.0
                
                print(f"Analysis complete: BPM: {track.bpm:.1f}")
                
            except Exception as e:
                print(f"Audio analysis failed (using defaults): {e}")
                # Create a simple waveform as fallback
                track.waveform_data = np.sin(np.linspace(0, 4*np.pi, 1000)) * 0.5
                track.bpm = 120.0
            
            # Reset playback state
            track.position = 0.0
            track.start_time = 0.0
            track.pause_time = 0.0
            track.is_playing = False
            track.is_paused = False
            track.is_loaded = True
            
            return True
            
        except Exception as e:
            print(f"Error loading track {track_id}: {e}")
            return False
    
    def play_track(self, track_id: int) -> bool:
        """Start playing the specified track using custom audio player"""
        try:
            if track_id not in self.tracks:
                return False
            
            track = self.tracks[track_id]
            if not track.is_loaded:
                print(f"Track {track_id} not loaded")
                return False
            
            # Use custom audio player for real seeking
            if track.custom_player:
                # Auto-recovery check before playing
                track.custom_player.auto_recover_check()
                
                # Stop pygame channel to prevent interference
                if track.channel:
                    track.channel.stop()
                    track.channel = None
                
                result = track.custom_player.play()
                if result:
                    track.is_playing = True
                    track.is_paused = False
                    track.start_time = time.time() - track.position
                    print(f"Custom audio playback started from {track.position:.2f}s")
                    print(f"Track {track_id} playing with custom audio from {track.position:.2f}s")
                    return True
                else:
                    print(f"Custom audio player failed to start track {track_id}")
                    # Don't fall back to pygame - fix the custom player instead
                    return False
            
            # Fallback to pygame only if no custom player exists
            if track.sound and not track.custom_player:
                if track.channel:
                    track.channel.stop()
                
                track.channel = pygame.mixer.find_channel()
                if track.channel is None:
                    track.channel = pygame.mixer.Channel(track_id - 1)
                
                track.channel.play(track.sound)
                track.is_playing = True
                track.is_paused = False
                track.start_time = time.time() - track.position
                
                print(f"Track {track_id} playing with pygame fallback from {track.position:.2f}s")
                return True
            
            print(f"No audio player available for track {track_id}")
            return False
            
        except Exception as e:
            print(f"Error playing track {track_id}: {e}")
            return False
    
    def stop_track(self, track_id: int) -> bool:
        """Stop playing the specified track"""
        try:
            if track_id not in self.tracks:
                return False
            
            track = self.tracks[track_id]
            if track.channel:
                track.channel.stop()
            
            track.is_playing = False
            track.position = 0.0
            
            print(f"Track {track_id} stopped")
            return True
            
        except Exception as e:
            print(f"Error stopping track {track_id}: {e}")
            return False
    
    def pause_track(self, track_id: int) -> bool:
        """Pause playing the specified track using custom audio player"""
        try:
            if track_id not in self.tracks:
                return False
            
            track = self.tracks[track_id]
            if track.is_playing:
                # Use custom audio player
                if track.custom_player:
                    # Stop pygame channel to prevent interference
                    if track.channel:
                        track.channel.stop()
                        track.channel = None
                    
                    result = track.custom_player.pause()
                    if result:
                        track.position = track.custom_player.get_position()
                        track.is_playing = False
                        track.is_paused = True
                        print(f"Custom audio paused at {track.position:.2f}s")
                        print(f"Track {track_id} paused at {track.position:.2f}s with custom audio")
                        return True
                
                # Fallback to pygame only if no custom player
                if track.channel and not track.custom_player:
                    current_time = time.time()
                    track.position = max(0.0, min(current_time - track.start_time, track.duration))
                    track.pause_time = current_time
                    track.channel.stop()
                    track.is_playing = False
                    track.is_paused = True
                    print(f"Track {track_id} paused at {track.position:.2f}s with pygame")
                    return True
            
            return False
            
        except Exception as e:
            print(f"Error pausing track {track_id}: {e}")
            return False
    
    def resume_track(self, track_id: int) -> bool:
        """Resume playing a paused track"""
        try:
            if track_id not in self.tracks:
                return False
            
            track = self.tracks[track_id]
            if track.is_paused and track.is_loaded:
                # Resume is the same as play since we maintain position
                track.is_paused = False
                return self.play_track(track_id)
            
            return False
            
        except Exception as e:
            print(f"Error resuming track {track_id}: {e}")
            return False
    
    def seek_track(self, track_id: int, position_seconds: float) -> bool:
        """Seek to a specific position using custom audio player (no restart!)"""
        try:
            if track_id not in self.tracks:
                return False
            
            track = self.tracks[track_id]
            if not track.is_loaded:
                return False
            
            # Clamp position to valid range
            position_seconds = max(0.0, min(position_seconds, track.duration))
            
            # Use custom audio player for true seeking
            if track.custom_player:
                # Auto-recovery check before seeking
                track.custom_player.auto_recover_check()
                
                result = track.custom_player.seek(position_seconds)
                if result:
                    track.position = position_seconds
                    print(f"🎛️ T{track_id}: Audio seek to {position_seconds:.1f}s")
                    # No restart needed - custom player continues from new position!
                    return True
                else:
                    print(f"❌ Custom audio seek failed for track {track_id}")
                    # Try recovery and seek again
                    if track.custom_player.recover_stream():
                        return track.custom_player.seek(position_seconds)
                    return False
            
            # Fallback: Update position for visual feedback (pygame can't truly seek)
            track.position = position_seconds
            if track.is_playing:
                track.start_time = time.time() - position_seconds
            
            print(f"⚠️ Using pygame fallback seek for track {track_id}")
            return True
            
        except Exception as e:
            print(f"Error seeking track {track_id}: {e}")
            return False
    
    def toggle_play_pause(self, track_id: int) -> bool:
        """Toggle play/pause state of the specified track"""
        try:
            if track_id not in self.tracks:
                return False
            
            track = self.tracks[track_id]
            if not track.is_loaded:
                return False
            
            if track.is_playing:
                # Currently playing -> pause
                return self.pause_track(track_id)
            elif track.is_paused:
                # Currently paused -> resume
                return self.resume_track(track_id)
            else:
                # Stopped -> play from beginning or current position
                return self.play_track(track_id)
                
        except Exception as e:
            print(f"Error toggling play/pause for track {track_id}: {e}")
            return False
            
            # Update the track position
            track.position = position_seconds
            
            # If the track was playing, restart it with adjusted timing
            if was_playing:
                # Get an available channel
                track.channel = pygame.mixer.find_channel()
                if track.channel is None:
                    track.channel = pygame.mixer.Channel(0)
                
                # Play the full track
                track.channel.play(track.sound, loops=0)
                track.is_playing = True
                # Adjust start_time to make the position tracking show the correct time
                track.start_time = time.time() - position_seconds
                
                print(f"Track {track_id} seeked to {position_seconds:.1f}s and playing with pygame (simulated)")
                return True
            else:
                print(f"Track {track_id} position set to {position_seconds:.1f}s (paused)")
                return True
                
        except Exception as e:
            print(f"Error seeking track {track_id}: {e}")
            return False
    
    def get_track_position(self, track_id: int) -> float:
        """Get current playback position using custom audio player"""
        try:
            if track_id not in self.tracks:
                return 0.0
            
            track = self.tracks[track_id]
            if not track.is_loaded:
                return 0.0
            
            # Use custom player position if available (true position!)
            if track.custom_player:
                # Check stream health and recover if needed
                if track.is_playing:
                    if not track.custom_player.is_stream_active():
                        print(f"🔄 Stream lost for track {track_id}, attempting recovery...")
                        if track.custom_player.recover_stream():
                            print(f"✅ Stream recovered for track {track_id}")
                        else:
                            print(f"❌ Stream recovery failed for track {track_id}")
                            track.is_playing = False  # Mark as stopped if recovery fails
                
                return track.custom_player.get_position()
            
            # Fallback: Calculate position based on elapsed time
            if track.is_playing:
                # Calculate real-time position based on elapsed time
                current_time = time.time()
                elapsed = current_time - track.start_time
                position = max(0.0, min(elapsed, track.duration))
                # Update the stored position for consistency
                track.position = position
                return position
            else:
                # Return stored position when paused/stopped
                return track.position
                
        except Exception as e:
            print(f"Error getting position for track {track_id}: {e}")
            return 0.0
    
    def get_track_position_normalized(self, track_id: int) -> float:
        """Get current playback position as a percentage (0.0 to 1.0)"""
        try:
            if track_id not in self.tracks:
                return 0.0
            
            track = self.tracks[track_id]
            if not track.is_loaded or track.duration <= 0:
                return 0.0
            
            position = self.get_track_position(track_id)
            return min(position / track.duration, 1.0)
            
        except Exception as e:
            print(f"Error getting normalized position for track {track_id}: {e}")
            return 0.0
    
    def set_voice_isolation(self, track_id: int, enabled: bool, mode: str = 'remove', strength: float = 0.8) -> bool:
        """Set voice isolation for a track"""
        try:
            if track_id not in self.tracks:
                return False
            
            track = self.tracks[track_id]
            track.voice_isolation['enabled'] = enabled
            track.voice_isolation['mode'] = mode
            track.voice_isolation['strength'] = max(0.0, min(1.0, strength))
            
            # Apply to custom audio player if available
            if track.custom_player:
                track.custom_player.set_vocal_settings(enabled, mode, strength)
            
            print(f"🎤 Track {track_id}: Voice {'muted' if enabled and mode == 'remove' else 'isolated' if enabled and mode == 'isolate' else 'normal'} at {strength:.1f} strength")
            return True
            
        except Exception as e:
            print(f"Error setting voice isolation for track {track_id}: {e}")
            return False
    
    def toggle_voice_isolation(self, track_id: int) -> bool:
        """Toggle voice isolation on/off"""
        try:
            if track_id not in self.tracks:
                return False
            
            track = self.tracks[track_id]
            track.voice_isolation['enabled'] = not track.voice_isolation['enabled']
            
            # Apply to custom audio player if available
            if track.custom_player:
                enabled = track.custom_player.toggle_vocal_mute()
                track.voice_isolation['enabled'] = enabled
            
            status = "🎤 MUTED" if track.voice_isolation['enabled'] else "🎤 NORMAL"
            print(f"Track {track_id}: {status}")
            return track.voice_isolation['enabled']
            
        except Exception as e:
            print(f"Error toggling voice isolation for track {track_id}: {e}")
            return False
    
    def set_track_volume(self, track_id: int, volume: float) -> bool:
        """Set volume for a specific track (0.0 to 1.0)"""
        try:
            if track_id not in self.tracks:
                return False
            
            track = self.tracks[track_id]
            track.volume = max(0.0, min(1.0, volume))
            
            if track.channel:
                track.channel.set_volume(track.volume)
            
            return True
            
        except Exception as e:
            print(f"Error setting track {track_id} volume: {e}")
            return False
    
    def set_crossfader(self, position: float):
        """Set crossfader position (-1.0 = full left, 1.0 = full right)"""
        self.crossfader_position = max(-1.0, min(1.0, position))
        
        # Calculate volumes for each track based on crossfader
        left_volume = max(0.0, 1.0 - (self.crossfader_position + 1.0) / 2.0)
        right_volume = max(0.0, (self.crossfader_position + 1.0) / 2.0)
        
        # Apply to tracks
        self.set_track_volume(1, left_volume * self.tracks[1].volume)
        self.set_track_volume(2, right_volume * self.tracks[2].volume)
    
    def set_eq(self, track_id: int, freq_band: str, gain: float) -> bool:
        """Set EQ for a specific frequency band"""
        try:
            if track_id not in self.tracks:
                return False
            
            track = self.tracks[track_id]
            if freq_band in track.eq_settings:
                track.eq_settings[freq_band] = max(-20.0, min(20.0, gain))
                
                # Apply EQ to custom audio player if available
                if track.custom_player:
                    track.custom_player.set_eq(freq_band, gain)
                
                return True
            
            return False
            
        except Exception as e:
            print(f"Error setting EQ for track {track_id}: {e}")
            return False
    
    def set_volume(self, track_id: int, volume: float) -> bool:
        """Set volume for a track (0.0 to 1.0)"""
        try:
            if track_id not in self.tracks:
                return False
            
            track = self.tracks[track_id]
            track.volume = max(0.0, min(1.0, volume))
            
            # Apply volume to custom audio player if available
            if track.custom_player:
                track.custom_player.set_volume(volume)
            
            # Also set pygame mixer volume if using pygame fallback
            if track.channel:
                track.channel.set_volume(volume)
            
            return True
            
        except Exception as e:
            print(f"Error setting volume for track {track_id}: {e}")
            return False

    def sync_bpm(self):
        """Synchronize BPM between loaded tracks"""
        track1 = self.tracks[1]
        track2 = self.tracks[2]
        
        if track1.is_loaded and track2.is_loaded:
            # Use the average BPM as master
            self.master_bpm = (track1.bpm + track2.bpm) / 2.0
            
            # Calculate tempo ratios for each track
            track1.tempo_ratio = self.master_bpm / track1.bpm
            track2.tempo_ratio = self.master_bpm / track2.bpm
            
            print(f"BPM synced to {self.master_bpm:.1f}")
            print(f"Track 1 ratio: {track1.tempo_ratio:.3f}")
            print(f"Track 2 ratio: {track2.tempo_ratio:.3f}")
    
    def sync_track_to_bpm(self, track_id: int, target_bpm: float):
        """Sync a specific track to target BPM"""
        if track_id not in self.tracks:
            return False
            
        track = self.tracks[track_id]
        if not track.is_loaded or track.bpm <= 0:
            return False
        
        # Calculate the tempo ratio needed
        original_bpm = track.bpm
        tempo_ratio = target_bpm / original_bpm
        
        # Apply tempo change (limit to reasonable range)
        tempo_ratio = max(0.5, min(2.0, tempo_ratio))  # 50% to 200% speed
        track.tempo_ratio = tempo_ratio
        
        # Update effective BPM
        track.bpm = original_bpm * tempo_ratio
        
        # Apply to custom player if available
        if track.custom_player:
            track.custom_player.set_speed(tempo_ratio)
        
        print(f"Track {track_id} synced: {original_bpm:.1f} → {track.bpm:.1f} BPM (ratio: {tempo_ratio:.3f})")
        return True
    
    def auto_sync_to_faster_track(self):
        """Automatically sync slower track to faster track"""
        track1 = self.tracks[1]
        track2 = self.tracks[2]
        
        if not (track1.is_loaded and track2.is_loaded):
            return False
        
        # Get original BPMs (before any tempo adjustments)
        bpm1 = track1.bpm / track1.tempo_ratio if track1.tempo_ratio > 0 else track1.bpm
        bpm2 = track2.bpm / track2.tempo_ratio if track2.tempo_ratio > 0 else track2.bpm
        
        # Sync slower track to faster track
        if bpm1 > bpm2:
            return self.sync_track_to_bpm(2, bpm1)
        elif bpm2 > bpm1:
            return self.sync_track_to_bpm(1, bpm2)
        
        return True  # Already matched
    
    def load_one_shot(self, name: str, file_path: str) -> bool:
        """Load a one-shot sample"""
        try:
            sound = pygame.mixer.Sound(file_path)
            self.one_shots[name] = sound
            print(f"One-shot '{name}' loaded")
            return True
        except Exception as e:
            print(f"Error loading one-shot '{name}': {e}")
            return False
    
    def play_one_shot(self, name: str) -> bool:
        """Play a one-shot sample"""
        try:
            if name in self.one_shots:
                self.one_shots[name].play()
                return True
            return False
        except Exception as e:
            print(f"Error playing one-shot '{name}': {e}")
            return False
    
    def get_track_waveform(self, track_id: int) -> Optional[np.ndarray]:
        """Get waveform data for visualization"""
        if track_id in self.tracks and self.tracks[track_id].is_loaded:
            return self.tracks[track_id].waveform_data
        return None
    
    def get_other_track(self, track_id: int) -> AudioTrack:
        """Get the other track (1->2, 2->1)"""
        other_id = 2 if track_id == 1 else 1
        return self.tracks[other_id]
    
    def update(self):
        """Update audio engine state (called in main loop)"""
        # Update track positions
        for track in self.tracks.values():
            if track.is_playing and track.channel:
                # Note: pygame doesn't provide easy position tracking
                # This would need more sophisticated implementation
                pass
    
    def set_effect(self, track_id: int, effect_id: str, enabled: bool, intensity: float = 0.5):
        """Set an audio effect for a track
        
        Args:
            track_id: Track number (1 or 2)
            effect_id: Effect identifier (flanger, phaser, reverb, delay, bitcrush, distortion)
            enabled: Whether effect is enabled
            intensity: Effect intensity (0.0 to 1.0)
        """
        if track_id not in self.tracks:
            return False
        
        track = self.tracks[track_id]
        
        # Initialize effects dict if not exists
        if not hasattr(track, 'effects'):
            track.effects = {}
        
        track.effects[effect_id] = {
            'enabled': enabled,
            'intensity': intensity
        }
        
        print(f"Track {track_id} - {effect_id}: {'ON' if enabled else 'OFF'} @ {int(intensity*100)}%")
        
        # Apply to CustomAudioPlayer if available - force immediate update
        if hasattr(track, 'audio_player') and track.audio_player:
            # Create a new copy to ensure reference is updated
            track.audio_player.effects = dict(track.effects)
            print(f"  ✓ Effects synced to audio player ({len(track.audio_player.effects)} effects)")
            
            # Verify the effect was actually copied
            if effect_id in track.audio_player.effects:
                print(f"  ✓ {effect_id} confirmed in audio player: {track.audio_player.effects[effect_id]}")
        else:
            print(f"  ⚠ No audio player available for track {track_id}")
        
        return True
    
    def get_effect_state(self, track_id: int, effect_id: str) -> Dict:
        """Get current state of an effect"""
        if track_id in self.tracks and hasattr(self.tracks[track_id], 'effects'):
            return self.tracks[track_id].effects.get(effect_id, {'enabled': False, 'intensity': 0.5})
        return {'enabled': False, 'intensity': 0.5}
    
    def cleanup(self):
        """Clean up audio resources"""
        print("Cleaning up audio engine...")
        for track in self.tracks.values():
            # Stop and cleanup custom audio players
            if hasattr(track, 'custom_player') and track.custom_player:
                try:
                    track.custom_player.stop()
                    track.custom_player.cleanup()
                except:
                    pass
                track.custom_player = None
            
            # Stop pygame channels
            if track.channel:
                try:
                    track.channel.stop()
                except:
                    pass
                track.channel = None
        pygame.mixer.quit()