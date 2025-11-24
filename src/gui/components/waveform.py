"""
Advanced Waveform Widget - Professional Audio Waveform Visualization

Enhanced waveform display with frequency spectrum colors, beat grid overlay,
zoom controls, and real-time playback position indicators.
"""

import pygame
import pygame.gfxdraw
import numpy as np
import time
from typing import Tuple, Dict, Any, Optional, List
import math
from .eq_visualizer import EQVisualizer
from ...utils.microphone_analyzer import get_microphone_analyzer


class AdvancedWaveformWidget:
    """Advanced waveform visualization component with frequency spectrum and beat grid"""
    
    def __init__(self, track_id: int, rect: pygame.Rect):
        """Initialize the advanced waveform widget"""
        self.track_id = track_id
        self.rect = rect
        self.waveform_data: Optional[np.ndarray] = None
        self.spectrum_data: Optional[Dict[str, np.ndarray]] = None  # Frequency spectrum data
        self.playback_position = 0.0  # Position as percentage (0.0 to 1.0)
        self.zoom_level = 1.0        # Zoom level (1.0 = normal, higher = zoomed in)
        self.zoom_center = 0.5       # Center point of zoom (0.0 to 1.0)
        self.offset = 0.0            # Horizontal offset for panning
        self.min_zoom = 0.1          # Maximum zoom out (see 10x more)
        self.max_zoom = 1000.0       # Maximum zoom in (see 1000x detail)
        self.loop_start = 0.0        # Loop start position (0.0 to 1.0)
        self.loop_end = 1.0          # Loop end position (0.0 to 1.0)
        
        # Beat grid and timing
        self.beat_positions = []     # List of beat positions (0.0 to 1.0)
        self.bar_positions = []      # List of bar positions (0.0 to 1.0)
        self.phrase_positions = []   # List of phrase positions (0.0 to 1.0)
        self.bpm = 120.0            # BPM for beat grid calculation
        self.duration = 0.0         # Track duration in seconds
        self.beats_per_bar = 4      # Standard 4/4 time
        self.bars_per_phrase = 8    # Standard 8-bar phrases
        
        # Hot cue markers
        self.hot_cues: Dict[int, float] = {}  # Cue ID -> position (0.0 to 1.0)
        
        # Visual settings - beat grid enabled for beat matching
        self.show_frequency_spectrum = False  # Disabled for clean HTML-style waveforms  
        self.show_beat_grid = True   # Enable beat grid for beat matching
        self.show_hot_cues = False   # Disabled for clean waveforms
        self.waveform_height_ratio = 1.0  # Use full widget height for waveform
        
        # EQ Visualization
        self.eq_visualizer = EQVisualizer(track_id, rect)
        self.show_eq_overlay = False  # Disabled by default to show clean waveforms
        
        # Live microphone input visualization
        self.show_microphone_input = False  # Toggle for live mic visualization
        self.microphone_analyzer = get_microphone_analyzer()
        self.mic_visualization_mode = 'waveform'  # 'waveform' or 'spectrum'
        
        # Live track audio visualization (shows actual playing music)
        self.show_live_track_audio = False  # Toggle for live track audio visualization
        self.live_audio_buffer = np.zeros(2048)  # Buffer for live audio visualization
        self.live_fft_data = np.zeros(1024)  # FFT data for live audio
        self.connected_track = None  # Reference to connected audio track
        
        # Waveform rendering style (simplified - just HTML style now)
        self.waveform_style = 'html'  # Always use HTML style
        
        # Performance optimization
        self._cached_waveform = None
        self._cache_zoom_level = None
        self._cache_position = None
    
    def set_waveform_data(self, audio_data: Optional[np.ndarray], sample_rate: int = 44100):
        """Set the waveform data and analyze frequency spectrum"""
        self.waveform_data = audio_data
        if audio_data is not None:
            self._analyze_frequency_spectrum(audio_data, sample_rate)
            self._invalidate_cache()
        
    def _analyze_frequency_spectrum(self, audio_data: np.ndarray, sample_rate: int):
        """Analyze audio data to extract frequency spectrum information"""
        if len(audio_data) == 0:
            return
            
        # Divide audio into frequency bands: Bass, Mid, High
        chunk_size = 2048  # FFT window size
        hop_size = chunk_size // 4  # Overlap for smoother analysis
        
        bass_data = []
        mid_data = []
        high_data = []
        
        for i in range(0, len(audio_data) - chunk_size, hop_size):
            chunk = audio_data[i:i + chunk_size]
            
            # Apply window function
            windowed = chunk * np.hanning(len(chunk))
            
            # Perform FFT
            fft = np.fft.rfft(windowed)
            freqs = np.fft.rfftfreq(len(windowed), 1/sample_rate)
            magnitudes = np.abs(fft)
            
            # Define frequency ranges
            bass_range = (freqs >= 20) & (freqs <= 250)      # Bass: 20Hz - 250Hz
            mid_range = (freqs > 250) & (freqs <= 4000)      # Mid: 250Hz - 4kHz
            high_range = (freqs > 4000) & (freqs <= 20000)   # High: 4kHz - 20kHz
            
            # Calculate energy in each band
            bass_energy = np.mean(magnitudes[bass_range]) if np.any(bass_range) else 0
            mid_energy = np.mean(magnitudes[mid_range]) if np.any(mid_range) else 0
            high_energy = np.mean(magnitudes[high_range]) if np.any(high_range) else 0
            
            bass_data.append(bass_energy)
            mid_data.append(mid_energy)
            high_data.append(high_energy)
        
        # Store spectrum data
        self.spectrum_data = {
            'bass': np.array(bass_data),
            'mid': np.array(mid_data),
            'high': np.array(high_data)
        }
        
        print(f"Waveform Track {self.track_id}: Analyzed {len(bass_data)} frequency spectrum chunks")
    
    def set_track_info(self, bpm: float, duration: float):
        """Set track BPM and duration for beat grid calculation"""
        self.bpm = bpm
        self.duration = duration
        self._calculate_beat_grid()
        self._invalidate_cache()
    
    def connect_to_track_for_sync(self, track):
        """Connect to audio track for real-time metronome sync"""
        self.connected_track = track
        print(f"🎵 Waveform {self.track_id}: Connected for metronome sync")
    
    def get_real_time_beat_position(self):
        """Get current beat position based on real-time track playback"""
        if not self.connected_track or not hasattr(self.connected_track, 'custom_player'):
            return None
            
        custom_player = self.connected_track.custom_player
        if not custom_player or not custom_player.is_playing:
            return None
            
        # Get real-time position from audio player
        current_time = custom_player.get_position()
        if current_time is None:
            return None
            
        # Apply speed/tempo ratio to get the musical time
        speed = custom_player.get_speed()
        musical_time = current_time * speed if speed > 0 else current_time
        
        # Calculate beat position with real tempo
        if self.bpm > 0:
            beats_per_second = (self.bpm * speed) / 60.0 if speed > 0 else self.bpm / 60.0
            current_beat = musical_time * beats_per_second
            return current_beat
        
        return None
    
    def _calculate_beat_grid(self):
        """Calculate precise beat grid positions using real-time sync if available"""
        if self.duration <= 0 or self.bpm <= 0:
            return
            
        # Use real-time sync if connected to playing track
        if (self.connected_track and hasattr(self.connected_track, 'custom_player') and 
            self.connected_track.custom_player and self.connected_track.custom_player.is_playing):
            
            # Get current speed/tempo for accurate beat timing
            speed = self.connected_track.custom_player.get_speed()
            effective_bpm = self.bpm * speed if speed > 0 else self.bpm
            
            print(f"🎵 Waveform {self.track_id}: Using real-time sync - Speed: {speed:.3f}x, Effective BPM: {effective_bpm:.1f}")
        else:
            effective_bpm = self.bpm
        
        # Store current BPM for countdown timer synchronization
        self.current_bpm = effective_bpm
        
        # Calculate beat timing with high precision
        beats_per_second = effective_bpm / 60.0
        beat_interval = 1.0 / beats_per_second  # Time between beats in seconds
        
        self.beat_positions = []
        self.bar_positions = []
        self.phrase_positions = []
        
        # Use a more precise starting point - analyze the actual audio for the first beat
        beat_offset = self._detect_first_beat_offset()
        
        # Apply any fine-tuning offset from real-time sync
        if hasattr(self, '_beat_grid_offset'):
            beat_offset += self._beat_grid_offset
        
        # Store beat offset for countdown timer synchronization
        self.beat_offset = beat_offset
        self.first_beat_offset = beat_offset  # Alternative name
        
        current_time = beat_offset
        beat_count = 0
        
        # Generate beat grid with high precision for metronome sync
        # Safety checks to prevent infinite loops
        if self.duration <= 0 or beat_interval <= 0:
            print(f"❌ Invalid duration ({self.duration}) or beat interval ({beat_interval}), skipping beat grid generation")
            return
            
        max_beats = int(self.duration / beat_interval) + 10  # Safety margin
        beat_limit = min(max_beats, 10000)  # Hard limit to prevent crashes
        
        while current_time < self.duration and beat_count < beat_limit:
            position = current_time / self.duration  # Convert to 0.0-1.0 range
            self.beat_positions.append(position)
            
            # Mark bar positions (every 4 beats) - these become the red tick marks
            if beat_count % self.beats_per_bar == 0:
                self.bar_positions.append(position)
            
            # Mark phrase positions (every 32 beats = 8 bars)
            if beat_count % (self.beats_per_bar * self.bars_per_phrase) == 0 and beat_count > 0:
                self.phrase_positions.append(position)
            
            current_time += beat_interval
            beat_count += 1
            
        if beat_count >= beat_limit:
            print(f"⚠️ Beat grid generation hit safety limit ({beat_limit} beats)")
        
        print(f"Waveform Track {self.track_id}: Generated synced beat grid - {len(self.beat_positions)} beats, {len(self.bar_positions)} bars @ {effective_bpm:.1f} BPM")
    
    def _detect_first_beat_offset(self):
        """Detect the time offset to the first beat in the audio"""
        if self.waveform_data is None or len(self.waveform_data) == 0:
            return 0.0
        
        try:
            # Use onset detection to find the first strong beat
            import librosa
            
            # Convert waveform data to the format librosa expects
            if isinstance(self.waveform_data, list):
                audio_data = np.array(self.waveform_data, dtype=np.float32)
            else:
                audio_data = self.waveform_data.astype(np.float32)
            
            # Analyze only the first 10 seconds for efficiency
            sample_rate = 44100
            max_samples = int(10 * sample_rate)
            if len(audio_data) > max_samples:
                audio_data = audio_data[:max_samples]
            
            # Detect onset times (beat starts)
            onset_frames = librosa.onset.onset_detect(
                y=audio_data, 
                sr=sample_rate, 
                units='time',
                hop_length=512
            )
            
            # Return the first onset time, or 0 if none detected
            if len(onset_frames) > 0:
                first_beat = float(onset_frames[0])
                print(f"🎵 Detected first beat at {first_beat:.3f}s")
                return first_beat
            else:
                return 0.0
                
        except Exception as e:
            print(f"❌ Beat offset detection failed: {e}")
            return 0.0
    
    def update_live_beat_grid(self):
        """Update beat grid with real-time metronome sync during playback"""
        if not self.connected_track or not hasattr(self.connected_track, 'custom_player'):
            return False
            
        custom_player = self.connected_track.custom_player
        if not custom_player or not custom_player.is_playing:
            return False
        
        # Prevent excessive updates that could cause crashes
        current_time = time.time()
        if hasattr(self, '_last_beat_grid_update'):
            if (current_time - self._last_beat_grid_update) < 0.5:  # Minimum 0.5 second between updates
                return False
            
        # Get current speed to detect tempo changes
        current_speed = custom_player.get_speed()
        if not hasattr(self, '_last_sync_speed'):
            self._last_sync_speed = current_speed
        
        # Check for significant tempo changes
        speed_changed = abs(current_speed - self._last_sync_speed) > 0.01  # 1% threshold
        
        # Check if enough time has passed for a beat grid refresh
        if not hasattr(self, '_last_beat_grid_update'):
            self._last_beat_grid_update = current_time
            
        time_for_update = (current_time - self._last_beat_grid_update) > 2.0  # Every 2 seconds
        
        # Recalculate beat grid if needed
        if speed_changed or time_for_update:
            try:
                self._last_sync_speed = current_speed
                self._last_beat_grid_update = current_time
                
                # Get current playback position for sync verification
                current_pos = custom_player.get_position()
                if current_pos is not None:
                    # Calculate where we expect the nearest beat to be
                    expected_beat_time = self._calculate_nearest_beat_time(current_pos, current_speed)
                    
                    # Fine-tune beat grid if we detect drift
                    if expected_beat_time is not None:
                        self._fine_tune_beat_grid(expected_beat_time, current_pos)
                
                self._calculate_beat_grid()
                self._invalidate_cache()
                return True
            except Exception as e:
                print(f"Error updating beat grid: {e}")
                return False
            
        return False
    
    def _calculate_nearest_beat_time(self, current_time, speed):
        """Calculate the time of the nearest beat based on BPM and current position"""
        if self.bpm <= 0:
            return None
            
        effective_bpm = self.bpm * speed
        beat_interval = 60.0 / effective_bpm  # Seconds between beats
        
        # Find the nearest beat boundary
        beat_number = round(current_time / beat_interval)
        nearest_beat_time = beat_number * beat_interval
        
        return nearest_beat_time
    
    def _fine_tune_beat_grid(self, expected_beat_time, actual_time):
        """Fine-tune beat grid alignment based on actual vs expected timing"""
        time_diff = actual_time - expected_beat_time
        
        # If the difference is significant, adjust our beat offset
        if abs(time_diff) > 0.05:  # More than 50ms difference
            if not hasattr(self, '_beat_grid_offset'):
                self._beat_grid_offset = 0.0
            
            # Gradually adjust offset to minimize drift
            self._beat_grid_offset += time_diff * 0.1  # 10% correction
            print(f"🎵 Fine-tuning beat grid: offset {self._beat_grid_offset:.3f}s")
    
    def add_hot_cue(self, cue_id: int, position: float):
        """Add or update a hot cue marker"""
        self.hot_cues[cue_id] = max(0.0, min(1.0, position))
        self._invalidate_cache()
        print(f"Waveform Track {self.track_id}: Added hot cue {cue_id + 1} at {position:.3f}")
    
    def remove_hot_cue(self, cue_id: int):
        """Remove a hot cue marker"""
        if cue_id in self.hot_cues:
            del self.hot_cues[cue_id]
            self._invalidate_cache()
            print(f"Waveform Track {self.track_id}: Removed hot cue {cue_id + 1}")
    
    def _invalidate_cache(self):
        """Invalidate rendering cache"""
        self._cached_waveform = None
        self._cache_zoom_level = None
        self._cache_position = None
    
    def set_playback_position(self, position: float):
        """Set current playback position (0.0 to 1.0) with auto-follow when zoomed"""
        old_position = self.playback_position
        self.playback_position = max(0.0, min(1.0, position))
        
        # Auto-follow the playback position when zoomed in
        if self.zoom_level > 1.0 and abs(position - old_position) > 0.001:  # Only if position actually changed
            self._auto_follow_playback_position()
    
    def _auto_follow_playback_position(self):
        """Automatically adjust zoom center to follow playback position when zoomed in"""
        if self.zoom_level <= 1.0:
            return  # No need to follow when not zoomed
        
        # Calculate the visible range
        visible_range = 1.0 / self.zoom_level
        current_start = max(0.0, self.zoom_center - visible_range / 2.0 + self.offset)
        current_end = min(1.0, current_start + visible_range)
        
        # Use smaller margin for extreme zoom levels to prevent disappearing
        if self.zoom_level > 32.0:
            margin = visible_range * 0.05  # 5% margin for extreme zoom
        elif self.zoom_level > 8.0:
            margin = visible_range * 0.10  # 10% margin for high zoom
        else:
            margin = visible_range * 0.15  # 15% margin for normal zoom
        
        needs_recentering = False
        
        # Check if position is completely outside visible range (immediate recentering)
        if self.playback_position < current_start or self.playback_position > current_end:
            needs_recentering = True
            print(f"🎯 Auto-follow: Position {self.playback_position:.3f} outside view [{current_start:.3f}, {current_end:.3f}] - recentering")
        
        # Check if position is approaching edges (smooth following)
        elif (self.playback_position < current_start + margin or 
              self.playback_position > current_end - margin):
            needs_recentering = True
        
        if needs_recentering:
            # Calculate new center position
            new_center = self.playback_position
            
            # Ensure new center keeps the view within track bounds
            half_range = visible_range / 2.0
            new_center = max(half_range, min(1.0 - half_range, new_center))
            
            # For extreme zoom, use immediate centering to prevent loss
            if self.zoom_level > 32.0:
                self.zoom_center = new_center
                self.offset = 0.0
            else:
                # Smooth transition for lower zoom levels
                center_diff = new_center - self.zoom_center
                if abs(center_diff) > visible_range * 0.5:  # Large jump needed
                    self.zoom_center = new_center
                    self.offset = 0.0
                else:
                    # Smooth interpolation
                    self.zoom_center += center_diff * 0.3  # 30% interpolation
            
            # Rate limiting to prevent excessive updates
            if hasattr(self, '_last_follow_time'):
                import time
                current_time = time.time()
                if current_time - self._last_follow_time < 0.05:  # Limit to 20Hz max for smooth following
                    return
            
            import time
            self._last_follow_time = time.time()
            self._invalidate_cache()
    
    def set_position(self, position: float):
        """Set current playback position (compatibility method)"""
        self.set_playback_position(position)
    
    def zoom_in(self, center_point: float = None):
        """Zoom in on the waveform for detailed view"""
        if center_point is None:
            center_point = self.playback_position
        
        old_zoom = self.zoom_level
        self.zoom_level = min(self.max_zoom, self.zoom_level * 2.0)  # Faster zoom
        
        # Adjust zoom center to keep the focus point stable
        if self.zoom_level != old_zoom:
            self.zoom_center = center_point
            self._invalidate_cache()
        
        print(f"Advanced Waveform Track {self.track_id}: Zoomed in to {self.zoom_level:.1f}x")
    
    def zoom_out(self, center_point: float = None):
        """Zoom out on the waveform for broader view"""
        if center_point is None:
            center_point = self.playback_position
        
        old_zoom = self.zoom_level
        self.zoom_level = max(self.min_zoom, self.zoom_level / 2.0)  # Faster zoom
        
        # Adjust zoom center to keep the focus point stable
        if self.zoom_level != old_zoom:
            self.zoom_center = center_point
            self._invalidate_cache()
        
        print(f"Advanced Waveform Track {self.track_id}: Zoomed out to {self.zoom_level:.1f}x")
    
    def reset_zoom(self):
        """Reset zoom to normal view"""
        self.zoom_level = 1.0
        self.zoom_center = 0.5
        self.offset = 0.0
        self._invalidate_cache()
        print(f"Advanced Waveform Track {self.track_id}: Reset zoom to normal")
    
    def toggle_frequency_spectrum(self):
        """Toggle frequency spectrum visualization"""
        self.show_frequency_spectrum = not self.show_frequency_spectrum
        self._invalidate_cache()
        print(f"Advanced Waveform Track {self.track_id}: Frequency spectrum {'ON' if self.show_frequency_spectrum else 'OFF'}")
    
    def toggle_beat_grid(self):
        """Toggle beat grid overlay"""
        self.show_beat_grid = not self.show_beat_grid
        self._invalidate_cache()
        print(f"Advanced Waveform Track {self.track_id}: Beat grid {'ON' if self.show_beat_grid else 'OFF'}")
    
    def toggle_hot_cues(self):
        """Toggle hot cue markers"""
        self.show_hot_cues = not self.show_hot_cues
        self._invalidate_cache()
        print(f"Advanced Waveform Track {self.track_id}: Hot cue markers {'ON' if self.show_hot_cues else 'OFF'}")
    
    def toggle_microphone_input(self):
        """Toggle live microphone input visualization"""
        self.show_microphone_input = not self.show_microphone_input
        
        if self.show_microphone_input:
            # Start microphone recording
            if not self.microphone_analyzer.is_active():
                success = self.microphone_analyzer.start_recording()
                if not success:
                    self.show_microphone_input = False
                    print(f"❌ Failed to start microphone for Track {self.track_id}")
                    return False
            print(f"🎤 Track {self.track_id}: Live microphone input {'ON' if self.show_microphone_input else 'OFF'}")
        else:
            # Stop microphone recording only if no other waveform is using it
            # Note: We'll let the global analyzer manage this
            print(f"🎤 Track {self.track_id}: Live microphone input OFF")
        
        self._invalidate_cache()
        return self.show_microphone_input
    
    def set_microphone_visualization_mode(self, mode: str):
        """Set microphone visualization mode ('waveform' or 'spectrum')"""
        if mode in ['waveform', 'spectrum']:
            self.mic_visualization_mode = mode
            print(f"🎤 Track {self.track_id}: Microphone mode set to {mode}")
            self._invalidate_cache()
    
    def toggle_live_track_audio(self):
        """Toggle live track audio visualization (shows actual playing music)"""
        self.show_live_track_audio = not self.show_live_track_audio
        print(f"🎵 Track {self.track_id}: Live track audio visualization {'ON' if self.show_live_track_audio else 'OFF'}")
        self._invalidate_cache()
        return self.show_live_track_audio
    
    def connect_to_track(self, track):
        """Connect this waveform to an audio track for live visualization"""
        self.connected_track = track
        if track and hasattr(track, 'custom_player') and track.custom_player:
            # Set up the visualization callback
            track.custom_player.set_visualization_callback(self._on_live_audio_data)
            print(f"🔗 Track {self.track_id}: Connected to audio track for live visualization")
        
    def _on_live_audio_data(self, audio_data: np.ndarray):
        """Callback to receive live audio data from playing track"""
        if self.show_live_track_audio and len(audio_data) > 0:
            # Update the live audio buffer with new data
            self.live_audio_buffer = audio_data.copy()
            
            # Calculate FFT for spectrum visualization if needed
            try:
                if len(audio_data) >= 1024:
                    fft_data = np.fft.fft(audio_data[:1024])
                    self.live_fft_data = np.abs(fft_data[:512])  # Only positive frequencies
                else:
                    # Pad with zeros if needed
                    padded_data = np.pad(audio_data, (0, 1024 - len(audio_data)))
                    fft_data = np.fft.fft(padded_data)
                    self.live_fft_data = np.abs(fft_data[:512])
            except Exception as e:
                pass  # Ignore FFT errors

    def update_live_audio_data(self, audio_data: np.ndarray):
        """Update the live audio data buffer (for compatibility with main window)"""
        if len(audio_data) > 0:
            self._on_live_audio_data(audio_data)
    
    def is_microphone_active(self) -> bool:
        """Check if microphone visualization is active"""
        return self.show_microphone_input and self.microphone_analyzer.is_active()
    
    def _draw_live_track_audio(self, screen: pygame.Surface, draw_rect: pygame.Rect, theme):
        """Draw live track audio with HTML-style visualization (shows actual playing music)"""
        if not self.show_live_track_audio or len(self.live_audio_buffer) == 0:
            return
        
        try:
            # Create trail effect (like HTML visualizer)
            trail_surface = pygame.Surface((draw_rect.width, draw_rect.height))
            trail_surface.set_alpha(38)  # HTML fade effect
            trail_surface.fill((0, 0, 0))
            screen.blit(trail_surface, draw_rect)
            
            # Draw HTML-style track audio visualization  
            self._draw_html_track_audio_style(screen, draw_rect)
            
            # Add live track indicator
            self._draw_live_track_indicator(screen, draw_rect, theme)
            
        except Exception as e:
            print(f"❌ Error drawing HTML-style track audio: {e}")
    
    def _draw_html_track_audio_style(self, surface: pygame.Surface, draw_rect: pygame.Rect):
        """Draw smooth HTML-style waveform for track audio (uses unified method)"""
        if len(self.live_audio_buffer) == 0:
            return
        
        # Use the unified HTML-style method
        self._draw_html_waveform_style(surface, draw_rect, {'waveform': self.live_audio_buffer})
    
    def _draw_live_track_indicator(self, surface: pygame.Surface, draw_rect: pygame.Rect, theme):
        """Draw indicator showing live track audio is active"""
        # Simple indicator in corner
        indicator_text = "🎵 LIVE TRACK"
        try:
            font = pygame.font.Font(None, 16)
            text_surface = font.render(indicator_text, True, (0, 255, 128))
            surface.blit(text_surface, (draw_rect.x + 5, draw_rect.y + 5))
        except:
            pass
    
    def toggle_beat_grid(self):
        """Toggle beat grid overlay"""
        self.show_beat_grid = not self.show_beat_grid
        self._invalidate_cache()
        print(f"Advanced Waveform Track {self.track_id}: Beat grid {'ON' if self.show_beat_grid else 'OFF'}")
    
    def _draw_live_microphone_waveform(self, screen: pygame.Surface, draw_rect: pygame.Rect, theme):
        """Draw live microphone input with HTML-style visualization"""
        if not self.is_microphone_active():
            return
        
        try:
            # Get live microphone data
            mic_data = self.microphone_analyzer.get_visualization_data()
            if not mic_data['is_active']:
                return
            
            # Create trail effect (like HTML visualizer background fade)
            trail_surface = pygame.Surface((draw_rect.width, draw_rect.height))
            trail_surface.set_alpha(38)  # HTML: rgba(0,0,0,0.15) ≈ 15% = 38/255
            trail_surface.fill((0, 0, 0))
            screen.blit(trail_surface, draw_rect)
            
            if self.mic_visualization_mode == 'spectrum':
                # HTML-style frequency spectrum
                self._draw_html_frequency_spectrum(screen, draw_rect, mic_data)
            else:
                # HTML-style waveform
                self._draw_html_waveform_style(screen, draw_rect, mic_data)
            
            # Add live indicator
            self._draw_live_indicator(screen, draw_rect, mic_data, theme)
            
        except Exception as e:
            print(f"❌ Error drawing HTML-style microphone waveform: {e}")
    

    
    def _draw_html_frequency_spectrum(self, surface: pygame.Surface, draw_rect: pygame.Rect, mic_data: Dict):
        """Draw simple HTML-style frequency spectrum that will show up"""
        freq_data = mic_data.get('spectrum', [])
        if not freq_data or len(freq_data) == 0:
            # Draw test bars to show the method is being called
            for i in range(10):
                x = draw_rect.x + i * (draw_rect.width // 10)
                height = 20 + i * 5
                pygame.draw.rect(surface, (255, 100, 255), 
                               (x, draw_rect.y + draw_rect.height - height, 
                                draw_rect.width // 10 - 2, height))
            return
        
        width = draw_rect.width
        height = draw_rect.height
        
        # Simple spectrum bars
        max_bars = min(64, len(freq_data))  # Reasonable number of bars
        bar_width = width / max_bars
        
        for i in range(max_bars):
            if i >= len(freq_data):
                break
                
            magnitude = freq_data[i]
            bar_height = int(magnitude * height)
            
            # HTML gradient colors (cyan to magenta)
            progress = i / max(1, max_bars - 1)
            if progress <= 0.5:
                t = progress * 2
                r = int(0 + (128 * t))
                g = int(240 * (1 - t))
                b = 255
            else:
                t = (progress - 0.5) * 2
                r = int(128 + (127 * t))
                g = 0
                b = 255
            
            # Draw visible bars
            x = draw_rect.x + int(i * bar_width)
            y = draw_rect.y + height - bar_height
            bar_rect = pygame.Rect(x, y, max(2, int(bar_width) - 1), bar_height)
            pygame.draw.rect(surface, (r, g, b), bar_rect)
    
    def _draw_live_waveform_data(self, surface: pygame.Surface, draw_rect: pygame.Rect, mic_data: Dict, colors: Dict, scale: int):
        """Draw live waveform data"""
        waveform_data = mic_data['waveform']
        if len(waveform_data) == 0:
            return
        
        surface_width = draw_rect.width * scale
        surface_height = draw_rect.height * scale
        baseline_y = surface_height - (3 * scale)  # Bottom baseline
        max_height = surface_height - (6 * scale)  # Use most of available height
        
        # Real-time amplitude analysis
        peak_level = mic_data['peak_level']
        rms_level = mic_data['rms_level']
        
        # Dynamic amplitude boost based on input level
        if peak_level > 0.01:  # If there's audible input
            dynamic_boost = min(8.0, 0.8 / (peak_level + 0.01))
        else:
            dynamic_boost = 1.0
        
        # Draw waveform with real-time data
        for x in range(surface_width):
            sample_idx = int(x * len(waveform_data) / surface_width)
            if sample_idx >= len(waveform_data):
                continue
            
            amplitude = waveform_data[sample_idx]
            
            # Scale amplitude with dynamic boost
            scaled_amplitude = abs(amplitude) * max_height * dynamic_boost * 0.7  # Conservative scaling
            scaled_amplitude = min(scaled_amplitude, max_height * 0.8)  # Clamp to 80% max
            
            waveform_y = baseline_y - scaled_amplitude
            waveform_y = max(waveform_y, 2 * scale)  # Keep within bounds
            
            # Intensity-based coloring
            intensity = min(1.0, abs(amplitude) * dynamic_boost * 4.0)
            
            # Multi-layer glow rendering
            if intensity > 0.1:  # Only draw visible amplitudes
                # Outer glow
                for glow_radius in range(6 * scale, 0, -2):
                    alpha_factor = (6 * scale - glow_radius) / (6 * scale)
                    glow_color = (*colors['glow_outer'][:3], int(colors['glow_outer'][3] * alpha_factor * intensity))
                    
                    if waveform_y < baseline_y:
                        pygame.draw.line(surface, glow_color, 
                                       (x, int(waveform_y) - glow_radius//2), 
                                       (x, baseline_y + glow_radius//2), glow_radius//2)
                
                # Core waveform line
                if waveform_y < baseline_y:
                    # Bright core
                    core_color = colors['core'] if intensity > 0.5 else colors['glow_inner']
                    pygame.draw.line(surface, core_color, (x, int(waveform_y)), (x, baseline_y), 2 * scale)
                    
                    # Peak highlights for high intensity
                    if intensity > 0.7:
                        pygame.draw.line(surface, colors['peak'], 
                                       (x, int(waveform_y)), (x, int(waveform_y) + 4 * scale), 3 * scale)
    
    def _draw_live_frequency_spectrum(self, surface: pygame.Surface, draw_rect: pygame.Rect, mic_data: Dict, colors: Dict, scale: int):
        """Draw live frequency spectrum visualization"""
        fft_data = mic_data['fft_data']
        frequency_bands = mic_data['frequency_bands']
        
        if len(fft_data) == 0:
            return
        
        surface_width = draw_rect.width * scale
        surface_height = draw_rect.height * scale
        baseline_y = surface_height - (3 * scale)
        max_height = surface_height - (6 * scale)
        
        # Draw frequency spectrum bars
        num_bars = min(64, surface_width // (4 * scale))  # Reasonable number of bars
        bar_width = surface_width // num_bars
        
        for bar_idx in range(num_bars):
            # Map bar to frequency data
            freq_start = int(bar_idx * len(fft_data) / num_bars)
            freq_end = int((bar_idx + 1) * len(fft_data) / num_bars)
            
            if freq_end > freq_start:
                # Average magnitude in this frequency range
                magnitude = np.mean(fft_data[freq_start:freq_end])
                
                # Scale magnitude
                bar_height = min(magnitude * max_height * 2.0, max_height * 0.9)
                
                if bar_height > 2 * scale:  # Only draw visible bars
                    x_start = bar_idx * bar_width
                    x_end = x_start + bar_width - scale  # Small gap between bars
                    
                    y_top = baseline_y - bar_height
                    
                    # Color based on frequency range
                    if bar_idx < num_bars * 0.3:  # Bass range
                        bar_color = (255, 100, 100, 200)  # Red for bass
                    elif bar_idx < num_bars * 0.7:  # Mid range
                        bar_color = (100, 255, 100, 200)  # Green for mids
                    else:  # High range
                        bar_color = (100, 100, 255, 200)  # Blue for highs
                    
                    # Draw bar with glow
                    for glow in range(3, 0, -1):
                        glow_color = (*bar_color[:3], bar_color[3] // glow)
                        glow_rect = pygame.Rect(x_start - glow, int(y_top) - glow, 
                                              x_end - x_start + 2*glow, int(bar_height) + 2*glow)
                        pygame.draw.rect(surface, glow_color, glow_rect)
                    
                    # Core bar
                    bar_rect = pygame.Rect(x_start, int(y_top), x_end - x_start, int(bar_height))
                    pygame.draw.rect(surface, bar_color, bar_rect)
    
    def _draw_live_indicator(self, screen: pygame.Surface, draw_rect: pygame.Rect, mic_data: Dict, theme):
        """Draw live recording indicator"""
        # Live indicator in top-right corner
        indicator_size = 12
        indicator_x = draw_rect.right - indicator_size - 5
        indicator_y = draw_rect.y + 5
        
        # Pulsing red circle for live recording
        pulse_factor = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.01)  # Pulsing animation
        indicator_radius = int(indicator_size * pulse_factor)
        
        # Glow effect
        for glow in range(4, 0, -1):
            glow_color = (255, 0, 0, 60 - glow * 10)
            pygame.draw.circle(screen, glow_color[:3], 
                             (indicator_x, indicator_y), indicator_radius + glow)
        
        # Core indicator
        pygame.draw.circle(screen, (255, 50, 50), (indicator_x, indicator_y), indicator_radius)
        
        # "LIVE" text
        try:
            font = pygame.font.Font(None, 16)
            live_text = font.render("🎤 LIVE", True, (255, 255, 255))
            text_rect = live_text.get_rect(topright=(draw_rect.right - 5, draw_rect.y + 25))
            screen.blit(live_text, text_rect)
        except:
            pass  # Ignore font errors
    
    def pan_waveform(self, delta: float):
        """Pan the waveform left or right when zoomed in"""
        if self.zoom_level > 1.0:
            # Calculate the visible range
            visible_range = 1.0 / self.zoom_level
            max_offset = (1.0 - visible_range) / 2.0
            
            self.offset = max(-max_offset, min(max_offset, self.offset + delta))
            print(f"Waveform Track {self.track_id}: Panned to offset {self.offset:.3f}")
    
    def handle_mouse_wheel(self, mouse_pos: Tuple[int, int], wheel_y: int):
        """Handle mouse wheel for zooming"""
        if self.rect.collidepoint(mouse_pos):
            # Calculate zoom center based on mouse position
            relative_x = (mouse_pos[0] - self.rect.x - 10) / max(1, self.rect.width - 20)
            zoom_center = max(0.0, min(1.0, relative_x))
            
            if wheel_y > 0:  # Scroll up = zoom in
                self.zoom_in(zoom_center)
            else:  # Scroll down = zoom out
                self.zoom_out(zoom_center)
            return True
        return False
    
    def handle_mouse_down(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button down - check for volume slider interaction"""
        if hasattr(self, 'volume_slider') and self.volume_slider:
            if self.volume_slider.contains_point(mouse_pos):
                self.volume_slider.on_mouse_down(mouse_pos, button)
                return True
        return False
    
    def handle_mouse_up(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button up - check for volume slider interaction"""
        if hasattr(self, 'volume_slider') and self.volume_slider:
            self.volume_slider.on_mouse_up(mouse_pos, button)
            return True
        return False
    
    def handle_mouse_motion(self, mouse_pos: Tuple[int, int]):
        """Handle mouse motion - check for volume slider interaction"""
        if hasattr(self, 'volume_slider') and self.volume_slider:
            self.volume_slider.on_mouse_motion(mouse_pos)
            return self.volume_slider.is_dragging
        return False
    
    def update_eq_settings(self, eq_settings: Dict[str, float]):
        """Update EQ settings for the visualizer"""
        if hasattr(self, 'eq_visualizer'):
            self.eq_visualizer.update_eq_settings(eq_settings)
    
    def set_eq_band(self, band: str, gain_db: float):
        """Set individual EQ band gain"""
        if hasattr(self, 'eq_visualizer'):
            self.eq_visualizer.set_eq_band(band, gain_db)
    
    def toggle_eq_overlay(self):
        """Toggle EQ visualization overlay"""
        self.show_eq_overlay = not self.show_eq_overlay
        if hasattr(self, 'eq_visualizer'):
            self.eq_visualizer.toggle_overlay()
    
    def _draw_gradient_waveform_line(self, screen: pygame.Surface, x: int, center_y: int, height: int, base_color: tuple, draw_rect: pygame.Rect):
        """Draw a high-definition vertical waveform line with gradient fade effect and anti-aliasing"""
        if height <= 0:
            return
        
        # Use higher resolution for smooth rendering (2x supersampling)
        super_width = 4
        super_height = height * 4
        
        # Create high-resolution temporary surface for anti-aliasing
        temp_surface = pygame.Surface((super_width, super_height * 2), pygame.SRCALPHA)
        
        # Draw smooth gradient with anti-aliased edges
        for y in range(super_height):
            # Calculate smooth alpha curve with exponential falloff for professional look
            normalized_y = y / super_height
            # Use smooth exponential curve instead of linear for more professional appearance
            alpha_ratio = (1.0 - normalized_y) ** 0.7  # Smooth exponential falloff
            alpha = int(255 * alpha_ratio)
            
            # Add subtle brightness boost at peaks for FL Studio-like appearance
            brightness_boost = 1.0 + (alpha_ratio * 0.3)  # 30% brightness boost at peaks
            enhanced_color = tuple(min(255, int(c * brightness_boost)) for c in base_color)
            
            color_with_alpha = (*enhanced_color, alpha)
            
            # Draw multiple pixels for anti-aliasing effect
            for sx in range(super_width):
                pygame.draw.rect(temp_surface, color_with_alpha, (sx, y, 1, 1))
        
        # Draw lower half (mirror) with same gradient
        for y in range(super_height):
            normalized_y = y / super_height
            alpha_ratio = (1.0 - normalized_y) ** 0.7
            alpha = int(255 * alpha_ratio)
            
            brightness_boost = 1.0 + (alpha_ratio * 0.3)
            enhanced_color = tuple(min(255, int(c * brightness_boost)) for c in base_color)
            color_with_alpha = (*enhanced_color, alpha)
            
            for sx in range(super_width):
                pygame.draw.rect(temp_surface, color_with_alpha, (sx, super_height + y, 1, 1))
        
        # Scale down the high-res surface with smooth filtering for anti-aliasing
        scaled_surface = pygame.transform.smoothscale(temp_surface, (super_width // 2, height * 2))
        
        # Blit the smooth, anti-aliased waveform to screen
        screen.blit(scaled_surface, (draw_rect.x + x - 1, draw_rect.y + center_y - height))
    
    def _draw_professional_waveform_data(self, screen: pygame.Surface, draw_rect: pygame.Rect, visible_data: list, theme, color_func=None):
        """Draw high-definition waveform data with professional FL Studio-like quality"""
        if len(visible_data) == 0:
            return
        
        center_y = draw_rect.height // 2
        max_height = int((draw_rect.height // 2) * 0.9)
        
        # Calculate optimal sampling for smooth curves (oversample for quality)
        render_width = draw_rect.width * 2  # 2x horizontal resolution for smoothness
        
        # Pre-calculate all waveform points for smooth interpolation
        waveform_points_upper = []
        waveform_points_lower = []
        
        for x in range(render_width):
            # High-precision sample interpolation
            sample_pos = x * len(visible_data) / render_width
            sample_idx = int(sample_pos)
            sample_fraction = sample_pos - sample_idx
            
            if sample_idx >= len(visible_data) - 1:
                continue
            
            # Linear interpolation for smooth curves between samples
            amplitude1 = abs(visible_data[sample_idx])
            amplitude2 = abs(visible_data[min(sample_idx + 1, len(visible_data) - 1)])
            interpolated_amplitude = amplitude1 + (amplitude2 - amplitude1) * sample_fraction
            
            # Apply gentle smoothing for professional appearance
            if len(waveform_points_upper) > 0:
                prev_amplitude = waveform_points_upper[-1][1]
                smoothing_factor = 0.15  # Gentle smoothing
                interpolated_amplitude = prev_amplitude * smoothing_factor + interpolated_amplitude * (1 - smoothing_factor)
            
            scaled_height = int(interpolated_amplitude * max_height * 2.0)  # Conservative scaling to ensure visibility
            scaled_height = min(scaled_height, max_height)
            
            screen_x = draw_rect.x + (x * draw_rect.width // render_width)
            upper_y = draw_rect.y + center_y - scaled_height
            lower_y = draw_rect.y + center_y + scaled_height
            
            waveform_points_upper.append((screen_x, upper_y))
            waveform_points_lower.append((screen_x, lower_y))
        
        # Draw smooth anti-aliased curves using polygon rendering
        if len(waveform_points_upper) > 2:
            # For standard waveform (no color function), use theme color
            if not color_func:
                base_color = theme.WAVEFORM_1 if self.track_id == 1 else theme.WAVEFORM_2
                
                # Create filled polygon for smooth gradient effect
                center_line = [(p[0], draw_rect.y + center_y) for p in waveform_points_upper]
                
                # Upper half polygon
                upper_polygon = waveform_points_upper + list(reversed(center_line))
                if len(upper_polygon) > 2:
                    self._draw_smooth_polygon_with_gradient(screen, upper_polygon, base_color, True)
                
                # Lower half polygon  
                lower_polygon = center_line + list(reversed(waveform_points_lower))
                if len(lower_polygon) > 2:
                    self._draw_smooth_polygon_with_gradient(screen, lower_polygon, base_color, False)
            else:
                # For frequency spectrum, draw segments with different colors
                segment_size = max(1, len(waveform_points_upper) // 50)  # Divide into segments for color variation
                
                for i in range(0, len(waveform_points_upper) - segment_size, segment_size):
                    segment_upper = waveform_points_upper[i:i + segment_size + 1]
                    segment_lower = waveform_points_lower[i:i + segment_size + 1]
                    
                    if len(segment_upper) < 2:
                        continue
                    
                    # Get color for this segment
                    sample_idx = i * len(visible_data) // len(waveform_points_upper)
                    segment_color = color_func(sample_idx)
                    
                    # Create center line for this segment
                    segment_center = [(p[0], draw_rect.y + center_y) for p in segment_upper]
                    
                    # Upper half polygon for this segment
                    upper_polygon = segment_upper + list(reversed(segment_center))
                    if len(upper_polygon) > 2:
                        self._draw_smooth_polygon_with_gradient(screen, upper_polygon, segment_color, True)
                    
                    # Lower half polygon for this segment
                    lower_polygon = segment_center + list(reversed(segment_lower))
                    if len(lower_polygon) > 2:
                        self._draw_smooth_polygon_with_gradient(screen, lower_polygon, segment_color, False)
    
    def _draw_smooth_polygon_with_gradient(self, screen: pygame.Surface, points: list, base_color: tuple, is_upper: bool):
        """Draw a smooth polygon with gradient fill for professional waveform appearance"""
        if len(points) < 3:
            return
        
        # Get bounding box
        min_x = min(p[0] for p in points)
        max_x = max(p[0] for p in points)
        min_y = min(p[1] for p in points)
        max_y = max(p[1] for p in points)
        
        width = max_x - min_x + 1
        height = max_y - min_y + 1
        
        if width <= 0 or height <= 0:
            return
        
        # Limit surface size for performance while maintaining quality
        max_surface_size = 2000
        if width > max_surface_size or height > max_surface_size:
            return
        
        # Create temporary surface for gradient with anti-aliasing
        temp_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        # Adjust points to temporary surface coordinates
        adjusted_points = [(p[0] - min_x, p[1] - min_y) for p in points]
        
        # Draw base polygon with anti-aliasing
        try:
            pygame.gfxdraw.aapolygon(temp_surface, adjusted_points, base_color)
            pygame.gfxdraw.filled_polygon(temp_surface, adjusted_points, base_color)
        except:
            # Fallback to regular polygon if gfxdraw fails
            pygame.draw.polygon(temp_surface, base_color, adjusted_points)
        
        # Apply professional gradient overlay
        gradient_steps = min(height, 64)  # Optimize gradient steps for performance
        step_size = height / gradient_steps
        
        for step in range(gradient_steps):
            y_start = int(step * step_size)
            y_end = int((step + 1) * step_size)
            
            if is_upper:
                # Upper half: more opaque at bottom (center), transparent at top
                alpha_ratio = (gradient_steps - step) / gradient_steps
            else:
                # Lower half: more opaque at top (center), transparent at bottom
                alpha_ratio = step / gradient_steps
            
            # Enhanced smooth curve for FL Studio-like professional appearance
            alpha_ratio = alpha_ratio ** 0.6  # Smoother exponential curve
            alpha = int(255 * alpha_ratio)
            
            # Add subtle brightness variation for depth
            brightness_factor = 1.0 + (alpha_ratio * 0.2)  # 20% brightness boost at peaks
            enhanced_color = tuple(min(255, int(c * brightness_factor)) for c in base_color)
            
            # Create gradient rectangle
            gradient_color = (*enhanced_color, alpha)
            gradient_rect = pygame.Rect(0, y_start, width, y_end - y_start)
            
            # Draw gradient step
            gradient_surf = pygame.Surface((width, y_end - y_start), pygame.SRCALPHA)
            gradient_surf.fill(gradient_color)
            
            # Blend with multiply for smoother gradients
            temp_surface.blit(gradient_surf, (0, y_start), special_flags=pygame.BLEND_PREMULTIPLIED)
        
        # Blit to main screen with smooth scaling if needed
        screen.blit(temp_surface, (min_x, min_y))
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the advanced waveform widget with all features"""
        # Background with cyberpunk colors
        pygame.draw.rect(screen, theme.WAVEFORM_BG, self.rect)
        
        # Choose track color scheme
        if self.track_id == 1:
            primary_color = theme.WAVEFORM_1
            accent_color = theme.NEON_CYAN
        else:
            primary_color = theme.WAVEFORM_2
            accent_color = theme.NEON_MAGENTA
        
        # Border with neon glow
        theme.draw_neon_rect(screen, self.rect, primary_color, 2, True)
        
        # Calculate waveform drawing area
        header_height = 30
        footer_height = 25
        waveform_rect = pygame.Rect(
            self.rect.x + 10,
            self.rect.y + header_height,
            self.rect.width - 20,
            int((self.rect.height - header_height - footer_height) * self.waveform_height_ratio)
        )
        
        # Draw waveform content
        if self.show_live_track_audio:
            # Draw live track audio visualization (actual playing music)
            self._draw_live_track_audio(screen, waveform_rect, theme)
        elif self.show_microphone_input and self.is_microphone_active():
            # Draw live microphone input instead of track waveform
            self._draw_live_microphone_waveform(screen, waveform_rect, theme)
        elif self.waveform_data is not None:
            # Draw beat grid overlay (behind waveform)
            if self.show_beat_grid:
                self._draw_beat_grid(screen, waveform_rect, theme)
            
            # Draw frequency spectrum waveform
            if self.show_frequency_spectrum and self.spectrum_data is not None:
                self._draw_frequency_spectrum_waveform(screen, waveform_rect, theme)
            else:
                self._draw_standard_waveform(screen, waveform_rect, theme)
            
            # Draw hot cue markers
            if self.show_hot_cues:
                self._draw_hot_cue_markers(screen, waveform_rect, theme)
                
            # Draw loop markers
            self._draw_loop_markers(screen, waveform_rect, theme)
        else:
            self._draw_placeholder(screen, waveform_rect, fonts, theme)
        
        # Draw playback position indicator (always on top)
        self._draw_playback_position(screen, waveform_rect, theme)
        
        # Draw header with track info and controls
        self._draw_header(screen, fonts, theme, accent_color)
        
        # Draw footer with zoom and position info
        self._draw_footer(screen, fonts, theme, accent_color)
        
        # Draw linked volume slider if it exists
        if hasattr(self, 'volume_slider') and self.volume_slider:
            self.volume_slider.render(screen, fonts, theme)
        
        # Draw EQ visualization overlay
        if self.show_eq_overlay and hasattr(self, 'eq_visualizer'):
            # Update animation
            self.eq_visualizer.animate_update()
            # Render overlay on the waveform area
            self.eq_visualizer.render_overlay(screen, waveform_rect, theme, fonts)
    
    def _draw_frequency_spectrum_waveform(self, screen: pygame.Surface, draw_rect: pygame.Rect, theme):
        """Draw ultra-modern frequency spectrum waveform with advanced visual effects"""
        if self.spectrum_data is None or len(self.waveform_data) == 0:
            self._draw_standard_waveform(screen, draw_rect, theme)
            return

        # Calculate visible range
        visible_range = 1.0 / self.zoom_level
        start_pos = max(0.0, self.zoom_center - visible_range / 2.0 + self.offset)
        end_pos = min(1.0, start_pos + visible_range)
        
        # Get data indices
        data_length = len(self.waveform_data)
        start_sample = int(start_pos * data_length)
        end_sample = int(end_pos * data_length)
        visible_data = self.waveform_data[start_sample:end_sample]
        
        if len(visible_data) == 0:
            return
        
        # Ultra-high resolution rendering (adaptive based on zoom to prevent lag)
        if self.zoom_level > 10.0:
            # High zoom - reduce quality to prevent lag
            render_scale = 1
        elif self.zoom_level > 5.0:
            # Medium zoom - balanced quality
            render_scale = 2
        else:
            # Normal zoom - maximum quality
            render_scale = 3
        internal_width = draw_rect.width * render_scale
        internal_height = draw_rect.height * render_scale
        
        # Create high-resolution surface with per-pixel alpha
        hires_surface = pygame.Surface((internal_width, internal_height), pygame.SRCALPHA)
        
        # Map spectrum data to waveform samples
        spectrum_length = len(self.spectrum_data['bass'])
        spectrum_ratio = spectrum_length / data_length
        
        # Ultra-modern baseline positioning
        baseline_y = internal_height - 3  # 1px from bottom at 3x scale
        max_height = internal_height - 3  # Use almost full container height
        
        # Advanced waveform analysis for ultra-dynamic effects
        waveform_points = []
        point_colors = []
        glow_points = []
        reflection_points = []
        
        # Pre-calculate dynamic amplitude boost and peak detection
        if len(visible_data) > 0:
            max_amplitude = max(abs(val) for val in visible_data)
            avg_amplitude = sum(abs(val) for val in visible_data) / len(visible_data)
            dynamic_boost = min(4.0, 2.0 / (max_amplitude + 0.05))  # Conservative dynamic boost
        else:
            dynamic_boost = 1.0
            avg_amplitude = 0.0
        
        # Generate ultra-smooth waveform with sub-pixel precision
        for x in range(internal_width):
            sample_idx = int(x * len(visible_data) / internal_width)
            if sample_idx >= len(visible_data):
                continue
                
            # High-precision amplitude with micro-interpolation
            amplitude = visible_data[sample_idx]
            
            # Advanced frequency analysis for ultra-dynamic coloring
            global_sample_idx = start_sample + int(sample_idx * len(visible_data) / internal_width)
            spectrum_idx = int(global_sample_idx * spectrum_ratio)
            spectrum_idx = min(spectrum_idx, spectrum_length - 1)
            
            # Enhanced frequency band analysis with neighboring averaging
            window_size = 3
            bass_values = []
            mid_values = []
            high_values = []
            
            for offset in range(-window_size, window_size + 1):
                idx = max(0, min(spectrum_length - 1, spectrum_idx + offset))
                bass_values.append(self.spectrum_data['bass'][idx] if idx < len(self.spectrum_data['bass']) else 0)
                mid_values.append(self.spectrum_data['mid'][idx] if idx < len(self.spectrum_data['mid']) else 0)
                high_values.append(self.spectrum_data['high'][idx] if idx < len(self.spectrum_data['high']) else 0)
            
            # Smooth frequency energies
            bass_energy = sum(bass_values) / len(bass_values)
            mid_energy = sum(mid_values) / len(mid_values)
            high_energy = sum(high_values) / len(high_values)
            
            # Normalize with enhanced contrast
            total_energy = bass_energy + mid_energy + high_energy + 0.001
            bass_ratio = (bass_energy / total_energy) ** 1.2  # Enhance contrast
            mid_ratio = (mid_energy / total_energy) ** 1.2
            high_ratio = (high_energy / total_energy) ** 1.2
            
            # Ultra-modern dynamic color system with smooth gradients
            intensity = min(1.0, abs(amplitude) * dynamic_boost * 4.0)
            
            # Advanced color mixing with electric gradients
            if bass_ratio > 0.4:
                # Bass-heavy: Deep electric purple to neon magenta
                r = max(0, min(255, int(120 + 135 * intensity * bass_ratio)))
                g = max(0, min(255, int(20 + 180 * intensity * (bass_ratio ** 0.7))))
                b = max(0, min(255, int(200 + 55 * intensity)))
            elif high_ratio > 0.35:
                # High-heavy: Electric cyan to brilliant white
                r = max(0, min(255, int(10 + 245 * intensity * (high_ratio ** 0.8))))
                g = max(0, min(255, int(180 + 75 * intensity)))
                b = max(0, min(255, int(255)))
            else:
                # Mid-heavy: Neon green to electric lime
                r = max(0, min(255, int(40 + 180 * intensity * (mid_ratio ** 0.9))))
                g = max(0, min(255, int(255)))
                b = max(0, min(255, int(60 + 140 * intensity * mid_ratio)))
            
            # Ensure brilliant colors within range
            color = (min(255, max(0, r)), min(255, max(0, g)), min(255, max(0, b)))
            
            # Enhanced amplitude scaling with conservative values to ensure visibility
            zoom_boost = max(1.5, self.zoom_level * 0.5)  # Conservative zoom boost
            scaled_amplitude = abs(amplitude) * max_height * zoom_boost * dynamic_boost
            # Clamp amplitude to prevent issues
            scaled_amplitude = min(scaled_amplitude, max_height * 0.7)  # Max 70% of available height
            waveform_y = baseline_y - scaled_amplitude
            waveform_y = max(waveform_y, draw_rect.y + 5)  # Keep within bounds with small margin
            
            waveform_points.append((x, int(waveform_y)))
            point_colors.append(color)
            
            # Create advanced glow points for ultra-modern effect
            if intensity > 0.25:  # Lower threshold for more glow
                glow_intensity = min(1.0, intensity * 1.8)
                glow_color = (*color, int(160 * glow_intensity))
                glow_radius = int(8 * render_scale * glow_intensity)
                glow_points.append(((x, int(waveform_y)), glow_color, glow_radius))
            
            # Generate reflection points for ultra-modern mirror effect
            if intensity > 0.15:
                reflection_y = baseline_y + (baseline_y - waveform_y) * 0.3  # 30% reflection
                reflection_alpha = int(80 * intensity * 0.6)  # Fade reflection
                reflection_color = (*color, reflection_alpha)
                reflection_points.append(((x, int(reflection_y)), reflection_color))
        
        # Draw ultra-advanced glow effects (background layer)
        for (glow_x, glow_y), glow_color, glow_radius in glow_points:
            # Multi-layer gradient glow with falloff
            for i in range(glow_radius, 0, -2):
                alpha = int((glow_color[3] * (glow_radius - i)) / glow_radius * 0.8)
                if alpha > 5:  # Only draw visible glow
                    glow_surf = pygame.Surface((i*2, i*2), pygame.SRCALPHA)
                    pygame.draw.circle(glow_surf, (*glow_color[:3], alpha), (i, i), i)
                    hires_surface.blit(glow_surf, (glow_x - i, glow_y - i), special_flags=pygame.BLEND_ADD)
        
        # Draw ultra-smooth main waveform with adaptive thickness
        if len(waveform_points) > 2:
            # Create micro-segments for ultimate smoothness
            segment_size = max(1, len(waveform_points) // 80)  # Ultra-fine segments
            
            for i in range(0, len(waveform_points) - segment_size, segment_size // 2):  # Overlap segments
                segment_points = waveform_points[i:i + segment_size + 1]
                segment_colors = point_colors[i:i + segment_size + 1]
                
                if len(segment_points) > 1:
                    # Smooth color interpolation
                    avg_r = sum(c[0] for c in segment_colors) // len(segment_colors)
                    avg_g = sum(c[1] for c in segment_colors) // len(segment_colors)
                    avg_b = sum(c[2] for c in segment_colors) // len(segment_colors)
                    segment_color = (avg_r, avg_g, avg_b)
                    
                    # Ultra-smooth anti-aliased lines with adaptive thickness
                    for j in range(len(segment_points) - 1):
                        start_pos = segment_points[j]
                        end_pos = segment_points[j + 1]
                        
                        # Dynamic thickness based on amplitude and zoom
                        amplitude_factor = 1 - abs(start_pos[1] - baseline_y) / max_height
                        thickness = max(1, int((2 + amplitude_factor * 2) * render_scale))
                        
                        # Ultra-high quality line rendering
                        try:
                            # Main line
                            pygame.gfxdraw.line(hires_surface, 
                                              int(start_pos[0]), int(start_pos[1]),
                                              int(end_pos[0]), int(end_pos[1]), 
                                              segment_color)
                            
                            # Add thickness with anti-aliasing
                            for t in range(1, thickness):
                                alpha = int(255 * (1 - t / thickness))
                                thick_color = (*segment_color, alpha)
                                
                                # Draw thickness layers
                                if start_pos[1] + t < internal_height:
                                    pygame.gfxdraw.line(hires_surface, 
                                                      int(start_pos[0]), int(start_pos[1] + t),
                                                      int(end_pos[0]), int(end_pos[1] + t), 
                                                      thick_color[:3])
                                if start_pos[1] - t >= 0:
                                    pygame.gfxdraw.line(hires_surface, 
                                                      int(start_pos[0]), int(start_pos[1] - t),
                                                      int(end_pos[0]), int(end_pos[1] - t), 
                                                      thick_color[:3])
                        except:
                            # Fallback to standard line
                            pygame.draw.line(hires_surface, segment_color, start_pos, end_pos, max(1, thickness//2))
        
        # Draw ultra-modern reflection effect
        for (ref_x, ref_y), ref_color in reflection_points:
            if len(ref_color) == 4 and ref_color[3] > 10:  # Only visible reflections
                reflection_surf = pygame.Surface((4, 4), pygame.SRCALPHA)
                pygame.draw.circle(reflection_surf, ref_color, (2, 2), 2)
                hires_surface.blit(reflection_surf, (ref_x - 2, ref_y - 2), special_flags=pygame.BLEND_ALPHA_SDL2)
        
        # Scale down with ultra-high quality filtering for final result
        final_surface = pygame.transform.smoothscale(hires_surface, (draw_rect.width, draw_rect.height))
        
        # Add subtle holographic scanline effect
        scanline_surface = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
        for y in range(0, draw_rect.height, 2):
            alpha = 6 + int(4 * abs(amplitude) if len(visible_data) > 0 else 6)
            pygame.draw.line(scanline_surface, (0, 255, 255, alpha), 
                           (0, y), (draw_rect.width, y), 1)
        
        # Add ultra-modern edge glow
        edge_glow = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
        glow_color = (0, 200, 255, 25)
        pygame.draw.rect(edge_glow, glow_color, (0, 0, draw_rect.width, 2))  # Top glow
        pygame.draw.rect(edge_glow, glow_color, (0, draw_rect.height-2, draw_rect.width, 2))  # Bottom glow
        
        # Composite ultra-modern final result
        screen.blit(final_surface, draw_rect)
        screen.blit(scanline_surface, draw_rect, special_flags=pygame.BLEND_ADD)
        screen.blit(edge_glow, draw_rect, special_flags=pygame.BLEND_ADD)

    def _draw_standard_waveform(self, screen: pygame.Surface, draw_rect: pygame.Rect, theme):
        """Draw beautiful HTML-style smooth waveform (same as live visualization)"""
        if len(self.waveform_data) == 0:
            return
        
        # Calculate visible range
        visible_range = 1.0 / self.zoom_level
        start_pos = max(0.0, self.zoom_center - visible_range / 2.0 + self.offset)
        end_pos = min(1.0, start_pos + visible_range)
        
        data_length = len(self.waveform_data)
        start_sample = int(start_pos * data_length)
        end_sample = int(end_pos * data_length)
        visible_data = self.waveform_data[start_sample:end_sample]
        
        if len(visible_data) == 0:
            return
        
        # Use the same HTML-style rendering as live visualization
        self._draw_html_waveform_style(screen, draw_rect, {'waveform': visible_data})
    
    def _draw_html_waveform_style(self, surface: pygame.Surface, draw_rect: pygame.Rect, mic_data: Dict):
        """Draw smooth HTML-style waveform (unified for both static and live)"""
        waveform_data = mic_data.get('waveform', [])
        if len(waveform_data) == 0:
            return
        
        # Convert to numpy array if it isn't already
        if not isinstance(waveform_data, np.ndarray):
            waveform_data = np.array(waveform_data)
        
        # Create smooth waveform like HTML visualizer
        width = draw_rect.width
        height = draw_rect.height
        center_y = draw_rect.y + height // 2
        
        # Beautiful gradient colors for each track
        if self.track_id == 1:
            # Track 1: Cyan to blue gradient
            start_color = (0, 255, 255)   # Cyan
            end_color = (0, 128, 255)     # Blue
        else:
            # Track 2: Magenta to purple gradient
            start_color = (255, 0, 255)   # Magenta  
            end_color = (128, 0, 255)     # Purple
        
        # Create smooth points for the waveform
        points = []
        for x in range(width):
            # Map x position to audio sample (smooth interpolation)
            sample_index = x * len(waveform_data) / width
            
            # Smooth interpolation between samples
            base_idx = int(sample_index)
            if base_idx >= len(waveform_data) - 1:
                amplitude = float(waveform_data[-1]) if len(waveform_data) > 0 else 0.0
            else:
                frac = sample_index - base_idx
                amplitude = float(waveform_data[base_idx]) * (1 - frac) + float(waveform_data[base_idx + 1]) * frac
            
            # Scale amplitude (use both positive and negative parts)
            scaled_amplitude = amplitude * height * 0.4  # Scale to fit nicely
            y = center_y - int(scaled_amplitude)  # Center around middle
            y = max(draw_rect.y, min(draw_rect.y + height - 1, y))
            
            points.append((draw_rect.x + x, y))
        
        if len(points) < 2:
            return
        
        # Draw multiple glow layers for beautiful HTML-style effect
        for glow_pass in range(3):
            glow_points = []
            for i, (x, y) in enumerate(points):
                # Calculate gradient color based on position
                progress = i / max(1, len(points) - 1)
                
                # Interpolate between start and end colors
                r = int(start_color[0] * (1 - progress) + end_color[0] * progress)
                g = int(start_color[1] * (1 - progress) + end_color[1] * progress)
                b = int(start_color[2] * (1 - progress) + end_color[2] * progress)
                
                # Glow layer properties
                if glow_pass == 0:
                    # Outer glow (subtle)
                    color = (r//4, g//4, b//4)
                    thickness = 5
                elif glow_pass == 1:
                    # Mid glow
                    color = (r//2, g//2, b//2)
                    thickness = 3
                else:
                    # Inner core (bright)
                    color = (r, g, b)
                    thickness = 1
                
                glow_points.append(((x, y), color))
            
            # Draw this glow layer with smooth lines
            if len(glow_points) > 1:
                try:
                    # Create line segments with individual colors
                    for i in range(len(glow_points) - 1):
                        start_pos, start_color = glow_points[i]
                        end_pos, end_color = glow_points[i + 1]
                        
                        # Average the colors for smooth transition
                        avg_color = (
                            (start_color[0] + end_color[0]) // 2,
                            (start_color[1] + end_color[1]) // 2,
                            (start_color[2] + end_color[2]) // 2
                        )
                        
                        pygame.draw.line(surface, avg_color, start_pos, end_pos, thickness)
                except:
                    # Fallback: draw all points with the same color
                    fallback_color = (r//2, g//2, b//2) if glow_pass < 2 else (r, g, b)
                    point_coords = [pos for pos, _ in glow_points]
                    if len(point_coords) > 1:
                        pygame.draw.lines(surface, fallback_color, False, point_coords, thickness)
        
        # Add subtle center line for reference
        center_line_color = tuple(int(c * 0.2) for c in start_color)
        pygame.draw.line(surface, center_line_color,
                        (draw_rect.x, center_y),
                        (draw_rect.x + draw_rect.width, center_y), 1)
    
    def _draw_beat_grid(self, screen: pygame.Surface, draw_rect: pygame.Rect, theme):
        """Draw professional beat grid overlay with prominent 4th beat markers"""
        # Calculate visible range for beat positions
        visible_range = 1.0 / self.zoom_level
        start_pos = max(0.0, self.zoom_center - visible_range / 2.0 + self.offset)
        end_pos = min(1.0, start_pos + visible_range)
        
        # Draw phrase markers (brightest)
        for phrase_pos in self.phrase_positions:
            if start_pos <= phrase_pos <= end_pos:
                relative_pos = (phrase_pos - start_pos) / visible_range
                x = draw_rect.x + int(relative_pos * draw_rect.width)
                pygame.draw.line(screen, theme.NEON_YELLOW,
                               (x, draw_rect.y), (x, draw_rect.y + draw_rect.height), 3)
        
        # Draw bar markers (RED TICK MARKS for beat matching every 4th beat)
        red_color = (255, 50, 50)  # Bright red for visibility
        for bar_pos in self.bar_positions:
            if start_pos <= bar_pos <= end_pos:
                relative_pos = (bar_pos - start_pos) / visible_range
                x = draw_rect.x + int(relative_pos * draw_rect.width)
                
                # Draw full-height red line for main beat matching
                pygame.draw.line(screen, red_color,
                               (x, draw_rect.y), (x, draw_rect.y + draw_rect.height), 3)
                
                # Add prominent red tick marks at TOP and BOTTOM
                tick_height = 15
                # Top tick
                pygame.draw.line(screen, red_color,
                               (x-2, draw_rect.y), (x+2, draw_rect.y), 4)
                pygame.draw.line(screen, red_color,
                               (x, draw_rect.y), (x, draw_rect.y + tick_height), 4)
                
                # Bottom tick  
                pygame.draw.line(screen, red_color,
                               (x-2, draw_rect.y + draw_rect.height), (x+2, draw_rect.y + draw_rect.height), 4)
                pygame.draw.line(screen, red_color,
                               (x, draw_rect.y + draw_rect.height - tick_height), (x, draw_rect.y + draw_rect.height), 4)
        
        # Draw beat markers (subtle) - every single beat
        if self.zoom_level > 1.5:  # Show individual beats when slightly zoomed
            for beat_pos in self.beat_positions:
                if start_pos <= beat_pos <= end_pos:
                    relative_pos = (beat_pos - start_pos) / visible_range
                    x = draw_rect.x + int(relative_pos * draw_rect.width)
                    # Subtle white lines for individual beats
                    pygame.draw.line(screen, (100, 100, 100, 80),
                                   (x, draw_rect.y), (x, draw_rect.y + draw_rect.height), 1)
    
    def _draw_hot_cue_markers(self, screen: pygame.Surface, draw_rect: pygame.Rect, theme):
        """Draw hot cue markers on the waveform"""
        # Calculate visible range
        visible_range = 1.0 / self.zoom_level
        start_pos = max(0.0, self.zoom_center - visible_range / 2.0 + self.offset)
        end_pos = min(1.0, start_pos + visible_range)
        
        # Hot cue colors (matching hot cue panel)
        cue_colors = [
            theme.NEON_PINK,    # Cue 1
            theme.NEON_CYAN,    # Cue 2
            theme.NEON_ORANGE,  # Cue 3
            theme.NEON_GREEN,   # Cue 4
            theme.NEON_YELLOW,  # Cue 5
            theme.NEON_MAGENTA, # Cue 6
            theme.NEON_BLUE,    # Cue 7
            theme.NEON_RED,     # Cue 8
        ]
        
        for cue_id, position in self.hot_cues.items():
            if start_pos <= position <= end_pos:
                relative_pos = (position - start_pos) / visible_range
                x = draw_rect.x + int(relative_pos * draw_rect.width)
                
                # Get color for this cue
                color = cue_colors[cue_id % len(cue_colors)]
                
                # Draw marker line
                pygame.draw.line(screen, color,
                               (x, draw_rect.y), (x, draw_rect.y + draw_rect.height), 4)
                
                # Draw cue number
                cue_text = str(cue_id + 1)
                try:
                    font = pygame.font.Font(None, 16)
                    text_surface = font.render(cue_text, True, color)
                    text_rect = text_surface.get_rect(center=(x, draw_rect.y - 10))
                    screen.blit(text_surface, text_rect)
                except:
                    pass  # Ignore font errors
    
    def _draw_header(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme, accent_color):
        """Draw header with track info and controls"""
        header_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, 25)
        
        # Track label with microphone and live track status
        label_text = f"TRACK {self.track_id} • ADVANCED WAVEFORM"
        if self.show_live_track_audio:
            label_text += " • 🎵 LIVE TRACK AUDIO"
        elif self.show_microphone_input and self.is_microphone_active():
            label_text += " • 🎤 LIVE INPUT"
        elif self.show_frequency_spectrum:
            label_text += " • SPECTRUM"
        if self.show_beat_grid:
            label_text += " • GRID"
            
        label_surface = theme.create_neon_text(fonts['small'], label_text, accent_color, 1)
        screen.blit(label_surface, (header_rect.x + 5, header_rect.y + 2))
        
        # Zoom level indicator (only show if not using live visualization)
        if not (self.show_live_track_audio or (self.show_microphone_input and self.is_microphone_active())):
            zoom_text = f"ZOOM: {self.zoom_level:.1f}x"
            zoom_surface = theme.create_neon_text(fonts['tiny'], zoom_text, theme.TEXT_PRIMARY, 1)
            zoom_rect = zoom_surface.get_rect(topright=(header_rect.right - 5, header_rect.y + 2))
            screen.blit(zoom_surface, zoom_rect)
        elif self.show_live_track_audio:
            # Show live track mode
            mode_text = "MODE: LIVE TRACK"
            mode_surface = theme.create_neon_text(fonts['tiny'], mode_text, theme.NEON_GREEN, 1)
            mode_rect = mode_surface.get_rect(topright=(header_rect.right - 5, header_rect.y + 2))
            screen.blit(mode_surface, mode_rect)
        else:
            # Show microphone mode
            mode_text = f"MODE: {self.mic_visualization_mode.upper()}"
            mode_surface = theme.create_neon_text(fonts['tiny'], mode_text, theme.NEON_GREEN, 1)
            mode_rect = mode_surface.get_rect(topright=(header_rect.right - 5, header_rect.y + 2))
            screen.blit(mode_surface, mode_rect)
    
    def _draw_footer(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme, accent_color):
        """Draw footer with position and control info"""
        footer_y = self.rect.bottom - 20
        
        # Position info
        if self.duration > 0:
            current_time = self.playback_position * self.duration
            minutes = int(current_time // 60)
            seconds = int(current_time % 60)
            total_minutes = int(self.duration // 60)
            total_seconds = int(self.duration % 60)
            
            time_text = f"{minutes:02d}:{seconds:02d} / {total_minutes:02d}:{total_seconds:02d}"
            time_surface = theme.create_neon_text(fonts['tiny'], time_text, theme.TEXT_PRIMARY, 1)
            screen.blit(time_surface, (self.rect.x + 5, footer_y))
        
        # BPM info
        if self.bpm > 0:
            bpm_text = f"BPM: {self.bpm:.1f}"
            bpm_surface = theme.create_neon_text(fonts['tiny'], bpm_text, accent_color, 1)
            bpm_rect = bpm_surface.get_rect(topright=(self.rect.right - 5, footer_y))
            screen.blit(bpm_surface, bpm_rect)
    
    def _draw_placeholder(self, screen: pygame.Surface, draw_rect: pygame.Rect, fonts: Dict[str, pygame.font.Font], theme):
        """Draw placeholder when no waveform data is available with auto neon text"""
        placeholder_text = "NO AUDIO DATA"
        text_surface = theme.create_auto_neon_text(fonts['medium'], placeholder_text, theme.TEXT_SECONDARY)
        text_rect = text_surface.get_rect(center=draw_rect.center)
        screen.blit(text_surface, text_rect)
        """Draw magnificent high-detail waveform with cyberpunk glow effects"""
        try:
            if self.waveform_data is None or len(self.waveform_data) == 0:
                return
            
            # Calculate drawing area
            draw_rect = pygame.Rect(
                self.rect.x + 10, 
                self.rect.y + 25, 
                self.rect.width - 20, 
                self.rect.height - 35
            )
            
            # Create surfaces for layered rendering
            glow_surface = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
            detail_surface = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
            
            # Enhanced cyberpunk color palette
            if self.track_id == 1:
                # Track 1 - Cyan theme
                waveform_colors = {
                    'glow_outer': (*theme.NEON_CYAN, 40),
                    'glow_mid': (*theme.NEON_CYAN, 100),
                    'glow_inner': (*theme.NEON_CYAN, 180),
                    'core': (*theme.NEON_CYAN, 255),
                    'peak': (255, 255, 255, 255),
                    'trough': (*theme.NEON_BLUE, 220),
                    'energy': (*theme.NEON_YELLOW, 150)
                }
            else:
                # Track 2 - Magenta theme
                waveform_colors = {
                    'glow_outer': (*theme.NEON_MAGENTA, 40),
                    'glow_mid': (*theme.NEON_MAGENTA, 100),
                    'glow_inner': (*theme.NEON_MAGENTA, 180),
                    'core': (*theme.NEON_MAGENTA, 255),
                    'peak': (255, 255, 255, 255),
                    'trough': (*theme.NEON_PINK, 220),
                    'energy': (*theme.NEON_ORANGE, 150)
                }
            
            data_length = len(self.waveform_data)
            if data_length == 0:
                return
            
            # Calculate zoom and panning
            visible_range = 1.0 / self.zoom_level
            start_pos = max(0.0, self.zoom_center - visible_range / 2.0 + self.offset)
            end_pos = min(1.0, start_pos + visible_range)
            
            # Calculate sample indices for the visible portion
            start_sample = int(start_pos * data_length)
            end_sample = int(end_pos * data_length)
            
            # Get the visible portion of waveform data
            visible_data = self.waveform_data[start_sample:end_sample]
            if len(visible_data) == 0:
                return
            
            # High-resolution sampling for detail
            samples_per_pixel = max(1, len(visible_data) // max(1, draw_rect.width))
            center_y = draw_rect.height // 2
            # Use almost full height for waveform amplitude
            max_height = int((draw_rect.height // 2) * 0.95)  # Use 95% of available height
            
            # Higher amplitude boost factor for better container fill
            amplitude_boost = 8.0  # More reasonable amplitude boost - was 20.0, now 8.0
            
            # Multi-pass rendering for magnificent effect
            for x in range(draw_rect.width):
                start_sample = int(x * samples_per_pixel)
                end_sample = min(start_sample + samples_per_pixel, len(visible_data))
                
                if start_sample >= len(visible_data):
                    break
                
                # Get detailed amplitude analysis from visible data
                segment = visible_data[start_sample:end_sample]
                if len(segment) == 0:
                    continue
                
                # Calculate multiple amplitude measures for detail
                max_amp = np.max(np.abs(segment))
                rms_amp = np.sqrt(np.mean(segment ** 2))
                peak_amp = np.max(segment)
                trough_amp = np.min(segment)
                
                # Scale to drawing area with amplitude boost for better visibility
                max_scaled = int(max_amp * max_height * amplitude_boost)
                rms_scaled = int(rms_amp * max_height * 0.7 * amplitude_boost)
                peak_scaled = int(abs(peak_amp) * max_height * amplitude_boost)
                trough_scaled = int(abs(trough_amp) * max_height * amplitude_boost)
                
                # Clamp values to prevent overflow
                max_scaled = min(max_scaled, max_height)
                rms_scaled = min(rms_scaled, max_height)
                peak_scaled = min(peak_scaled, max_height)
                trough_scaled = min(trough_scaled, max_height)
                
                # Layer 1: Outer glow (widest)
                for glow_offset in range(-3, 4):
                    alpha_factor = max(0, 1 - abs(glow_offset) / 3.0)
                    glow_color = tuple(int(c * alpha_factor) for c in waveform_colors['glow_outer'][:3]) + (int(waveform_colors['glow_outer'][3] * alpha_factor),)
                    
                    # Upper waveform glow
                    glow_top = max(0, center_y - max_scaled + glow_offset)
                    glow_bottom = min(draw_rect.height - 1, center_y + glow_offset)
                    if glow_top < glow_bottom:
                        pygame.draw.line(glow_surface, glow_color, (x, glow_top), (x, glow_bottom), 1)
                    
                    # Lower waveform glow
                    glow_top = max(0, center_y + glow_offset)
                    glow_bottom = min(draw_rect.height - 1, center_y + max_scaled + glow_offset)
                    if glow_top < glow_bottom:
                        pygame.draw.line(glow_surface, glow_color, (x, glow_top), (x, glow_bottom), 1)
                
                # Layer 2: Mid glow (energy visualization)
                if rms_amp > 0.05:  # Only for audible content
                    # Upper energy glow
                    energy_top = max(0, center_y - rms_scaled)
                    energy_bottom = min(draw_rect.height - 1, center_y)
                    pygame.draw.line(glow_surface, waveform_colors['glow_mid'], (x, energy_top), (x, energy_bottom), 2)
                    
                    # Lower energy glow
                    energy_top = max(0, center_y)
                    energy_bottom = min(draw_rect.height - 1, center_y + rms_scaled)
                    pygame.draw.line(glow_surface, waveform_colors['glow_mid'], (x, energy_top), (x, energy_bottom), 2)
                
                # Layer 3: Inner glow and detail
                # Core waveform structure
                core_top = max(0, center_y - peak_scaled)
                core_bottom = min(draw_rect.height - 1, center_y + trough_scaled)
                
                # Draw core waveform with detail
                if core_top < center_y:
                    pygame.draw.line(detail_surface, waveform_colors['core'], (x, core_top), (x, center_y), 1)
                if center_y < core_bottom:
                    pygame.draw.line(detail_surface, waveform_colors['core'], (x, center_y), (x, core_bottom), 1)
                
                # High-intensity peaks and troughs
                if max_amp > 0.7:  # High amplitude content
                    # Bright peak highlights
                    peak_y = max(0, center_y - peak_scaled)
                    pygame.draw.line(detail_surface, waveform_colors['peak'], (x, peak_y), (x, peak_y + 2), 2)
                    
                    # Deep trough highlights
                    trough_y = min(draw_rect.height - 1, center_y + trough_scaled)
                    pygame.draw.line(detail_surface, waveform_colors['trough'], (x, trough_y - 2), (x, trough_y), 2)
                
                # Energy density visualization
                if rms_amp > 0.3:  # High energy content
                    energy_center_top = max(0, center_y - int(rms_scaled * 0.3))
                    energy_center_bottom = min(draw_rect.height - 1, center_y + int(rms_scaled * 0.3))
                    pygame.draw.line(detail_surface, waveform_colors['energy'], 
                                   (x, energy_center_top), (x, energy_center_bottom), 1)
            
            # No center reference line needed for bottom-baseline waveforms
            
            # Composite all layers to screen with proper positioning
            screen.blit(glow_surface, draw_rect.topleft)
            screen.blit(detail_surface, draw_rect.topleft)
            
        except Exception as e:
            print(f"Error drawing magnificent waveform: {e}")
            # Fallback to simple visualization at bottom baseline
            baseline_y = draw_rect.y + draw_rect.height - 5
            fallback_color = theme.WAVEFORM_1 if self.track_id == 1 else theme.WAVEFORM_2
            pygame.draw.line(screen, fallback_color, 
                           (draw_rect.x, baseline_y), (draw_rect.right, baseline_y), 1)
    
    def _draw_placeholder(self, screen: pygame.Surface, draw_rect: pygame.Rect, fonts: Dict[str, pygame.font.Font], theme):
        """Draw placeholder when no waveform data is available with auto neon text"""
        placeholder_surface = theme.create_auto_neon_text(fonts['small'], "No audio loaded", theme.TEXT_SECONDARY)
        placeholder_rect = placeholder_surface.get_rect(center=draw_rect.center)
        screen.blit(placeholder_surface, placeholder_rect)
    
    def _draw_playback_position(self, screen: pygame.Surface, theme):
        """Draw the current playback position indicator with cyberpunk glow effect"""
        if self.playback_position >= 0:
            draw_rect = pygame.Rect(
                self.rect.x + 10, 
                self.rect.y + 25, 
                self.rect.width - 20, 
                self.rect.height - 35
            )
            
            position_x = draw_rect.x + int(self.playback_position * draw_rect.width)
            
            # Create a surface for the glow effect
            glow_surface = pygame.Surface((12, draw_rect.height + 20), pygame.SRCALPHA)
            
            # Draw multiple glow layers for magnificent cyberpunk effect
            for glow_layer in range(6, 0, -1):
                alpha = 40 - (glow_layer * 5)
                glow_width = glow_layer
                glow_color = (*theme.NEON_GREEN, alpha)  # Bright green cyberpunk glow
                
                # Draw glow line
                pygame.draw.line(glow_surface, glow_color, 
                               (6, 10), (6, draw_rect.height + 10), glow_width)
            
            # Draw bright core line
            pygame.draw.line(glow_surface, (150, 255, 150, 255), 
                           (6, 10), (6, draw_rect.height + 10), 2)
            pygame.draw.line(glow_surface, (255, 255, 255, 255), 
                           (6, 10), (6, draw_rect.height + 10), 1)
            
            # Blit the glow surface to the main screen
            screen.blit(glow_surface, (position_x - 6, draw_rect.y - 10))
            
            # Draw position marker at top and bottom
            marker_size = 8
            # Top marker (downward triangle)
            top_marker = [
                (position_x, draw_rect.y - 5),
                (position_x - marker_size, draw_rect.y - 15),
                (position_x + marker_size, draw_rect.y - 15)
            ]
            pygame.draw.polygon(screen, (0, 255, 100), top_marker)
            pygame.draw.polygon(screen, (255, 255, 255), top_marker, 1)
            
            # Bottom marker (upward triangle)
            bottom_marker = [
                (position_x, draw_rect.bottom + 5),
                (position_x - marker_size, draw_rect.bottom + 15),
                (position_x + marker_size, draw_rect.bottom + 15)
            ]
            pygame.draw.polygon(screen, (0, 255, 100), bottom_marker)
            pygame.draw.polygon(screen, (255, 255, 255), bottom_marker, 1)
    
    def _draw_tick_marks(self, screen: pygame.Surface, theme):
        """Draw beat tick marks with glow effects aligned with turntable positions"""
        draw_rect = pygame.Rect(
            self.rect.x + 10, 
            self.rect.y + 25, 
            self.rect.width - 20, 
            self.rect.height - 35
        )
        
        for i, tick_position in enumerate(self.tick_marks):
            if 0.0 <= tick_position <= 1.0:
                tick_x = draw_rect.x + int(tick_position * draw_rect.width)
                
                # Every 4th beat gets a glowing red tick mark (like turntable)
                if i % 4 == 0:
                    # Red downbeat with magnificent glow
                    height = 18
                    
                    # Draw multiple glow layers for dramatic effect
                    for glow_layer in range(4, 0, -1):
                        alpha = 60 - (glow_layer * 10)
                        glow_width = glow_layer
                        glow_surf = pygame.Surface((glow_width * 2 + 2, height + 8), pygame.SRCALPHA)
                        pygame.draw.line(glow_surf, (255, 50, 50, alpha), 
                                       (glow_width + 1, 4), (glow_width + 1, height + 4), glow_width)
                        screen.blit(glow_surf, (tick_x - glow_width - 1, draw_rect.y - 4))
                        screen.blit(glow_surf, (tick_x - glow_width - 1, draw_rect.bottom - height - 4))
                    
                    # Draw bright core red line
                    pygame.draw.line(screen, (255, 150, 150), (tick_x, draw_rect.y), (tick_x, draw_rect.y + height), 3)
                    pygame.draw.line(screen, (255, 150, 150), (tick_x, draw_rect.bottom - height), (tick_x, draw_rect.bottom), 3)
                    pygame.draw.line(screen, (255, 255, 255), (tick_x, draw_rect.y), (tick_x, draw_rect.y + height), 1)
                    pygame.draw.line(screen, (255, 255, 255), (tick_x, draw_rect.bottom - height), (tick_x, draw_rect.bottom), 1)
                    
                else:
                    # Subtle blue beat marks with light glow
                    height = 12
                    
                    # Light blue glow for regular beats
                    for glow_layer in range(2, 0, -1):
                        alpha = 40 - (glow_layer * 15)
                        glow_width = glow_layer
                        glow_surf = pygame.Surface((glow_width * 2 + 2, height + 4), pygame.SRCALPHA)
                        pygame.draw.line(glow_surf, (100, 150, 255, alpha), 
                                       (glow_width + 1, 2), (glow_width + 1, height + 2), glow_width)
                        screen.blit(glow_surf, (tick_x - glow_width - 1, draw_rect.y - 2))
                        screen.blit(glow_surf, (tick_x - glow_width - 1, draw_rect.bottom - height - 2))
                    
                    # Draw core blue line
                    pygame.draw.line(screen, (180, 200, 255), (tick_x, draw_rect.y), (tick_x, draw_rect.y + height), 2)
                    pygame.draw.line(screen, (180, 200, 255), (tick_x, draw_rect.bottom - height), (tick_x, draw_rect.bottom), 2)
    
    def _draw_loop_cycle_markers(self, screen: pygame.Surface, theme):
        """Draw loop cycle completion markers above and below waveform for beat matching"""
        draw_rect = pygame.Rect(
            self.rect.x + 10, 
            self.rect.y + 25, 
            self.rect.width - 20, 
            self.rect.height - 35
        )
        
        # Calculate zoom and panning to match waveform display
        visible_range = 1.0 / self.zoom_level
        start_pos = max(0.0, self.zoom_center - visible_range / 2.0 + self.offset)
        end_pos = min(1.0, start_pos + visible_range)
        
        for cycle_position in self.loop_cycle_marks:
            # Only draw markers that are visible in current zoom/pan view
            if start_pos <= cycle_position <= end_pos:
                # Calculate relative position within visible area
                relative_pos = (cycle_position - start_pos) / visible_range
                marker_x = draw_rect.x + int(relative_pos * draw_rect.width)
                
                # Define marker properties
                marker_width = 8
                marker_height = 20
                marker_color = (255, 60, 60)      # Bright red
                glow_color = (255, 120, 120, 180) # Red glow
                
                # ABOVE waveform - Loop cycle completion marker
                above_y = draw_rect.y - marker_height - 5
                
                # Draw glow effect above
                for glow_layer in range(3, 0, -1):
                    alpha = 60 - (glow_layer * 15)
                    glow_width = glow_layer * 2
                    glow_surf = pygame.Surface((marker_width + glow_width * 2, marker_height + 6), pygame.SRCALPHA)
                    
                    # Draw glowing rectangle
                    glow_rect = pygame.Rect(glow_width, 3, marker_width, marker_height)
                    pygame.draw.rect(glow_surf, (*glow_color[:3], alpha), glow_rect)
                    screen.blit(glow_surf, (marker_x - marker_width//2 - glow_width, above_y - 3))
                
                # Draw solid marker above
                marker_rect_above = pygame.Rect(marker_x - marker_width//2, above_y, marker_width, marker_height)
                pygame.draw.rect(screen, marker_color, marker_rect_above)
                pygame.draw.rect(screen, (255, 255, 255), marker_rect_above, 1)  # White border
                
                # Add "LOOP" text above the marker
                if hasattr(self, '_loop_font'):
                    loop_text = self._loop_font.render("LOOP", True, (255, 255, 255))
                else:
                    # Fallback if no font available
                    try:
                        loop_font = pygame.font.Font(None, 16)
                        loop_text = loop_font.render("LOOP", True, (255, 255, 255))
                    except:
                        loop_text = None
                
                if loop_text:
                    text_rect = loop_text.get_rect(center=(marker_x, above_y - 12))
                    screen.blit(loop_text, text_rect)
                
                # BELOW waveform - Loop cycle completion marker
                below_y = draw_rect.bottom + 5
                
                # Draw glow effect below
                for glow_layer in range(3, 0, -1):
                    alpha = 60 - (glow_layer * 15)
                    glow_width = glow_layer * 2
                    glow_surf = pygame.Surface((marker_width + glow_width * 2, marker_height + 6), pygame.SRCALPHA)
                    
                    # Draw glowing rectangle
                    glow_rect = pygame.Rect(glow_width, 3, marker_width, marker_height)
                    pygame.draw.rect(glow_surf, (*glow_color[:3], alpha), glow_rect)
                    screen.blit(glow_surf, (marker_x - marker_width//2 - glow_width, below_y - 3))
                
                # Draw solid marker below
                marker_rect_below = pygame.Rect(marker_x - marker_width//2, below_y, marker_width, marker_height)
                pygame.draw.rect(screen, marker_color, marker_rect_below)
                pygame.draw.rect(screen, (255, 255, 255), marker_rect_below, 1)  # White border
                
                # Add "LOOP" text below the marker
                if loop_text:
                    text_rect = loop_text.get_rect(center=(marker_x, below_y + marker_height + 12))
                    screen.blit(loop_text, text_rect)
    
    def _draw_loop_markers(self, screen: pygame.Surface, theme):
        """Draw loop start and end markers"""
        draw_rect = pygame.Rect(
            self.rect.x + 10, 
            self.rect.y + 25, 
            self.rect.width - 20, 
            self.rect.height - 35
        )
        
        # Loop start marker (green)
        loop_start_x = draw_rect.x + int(self.loop_start * draw_rect.width)
        pygame.draw.line(
            screen,
            (0, 255, 0),  # Green
            (loop_start_x, draw_rect.y),
            (loop_start_x, draw_rect.y + draw_rect.height),
            3
        )
        
        # Loop end marker (red)
        loop_end_x = draw_rect.x + int(self.loop_end * draw_rect.width)
        pygame.draw.line(
            screen,
            (255, 0, 0),  # Red
            (loop_end_x, draw_rect.y),
            (loop_end_x, draw_rect.y + draw_rect.height),
            3
        )
        
        # Loop region highlight (subtle white outline only)
        if self.loop_end > self.loop_start:
            loop_rect = pygame.Rect(
                loop_start_x,
                draw_rect.y,
                loop_end_x - loop_start_x,
                draw_rect.height
            )
            # Draw subtle white outline only (no fill)
            pygame.draw.rect(screen, (255, 255, 255, 120), loop_rect, 1)
    
    def update_layout(self, new_rect: pygame.Rect):
        """Update component layout when dragged/resized"""
        # Update main rect
        self.rect = new_rect
        
        # Update linked volume slider if it exists
        if hasattr(self, 'volume_slider') and self.volume_slider:
            # Position volume slider at the right edge of the waveform
            slider_width = self.volume_slider.rect.width
            volume_rect = pygame.Rect(
                new_rect.x + new_rect.width - slider_width,
                new_rect.y + 10,
                slider_width,
                new_rect.height - 20
            )
            self.volume_slider.update_layout(volume_rect)
        
        # Update EQ visualizer layout
        if hasattr(self, 'eq_visualizer'):
            self.eq_visualizer.update_layout(new_rect)
        
        print(f"Advanced Waveform {self.track_id} moved to {new_rect}")
        
    def _draw_playback_position(self, screen: pygame.Surface, draw_rect: pygame.Rect, theme):
        """Draw enhanced playback position indicator"""
        # Calculate visible range
        visible_range = 1.0 / self.zoom_level
        start_pos = max(0.0, self.zoom_center - visible_range / 2.0 + self.offset)
        end_pos = min(1.0, start_pos + visible_range)
        
        # Only draw if playback position is in visible range
        if start_pos <= self.playback_position <= end_pos:
            relative_pos = (self.playback_position - start_pos) / visible_range
            x = draw_rect.x + int(relative_pos * draw_rect.width)
            
            # Draw playback line with glow effect
            for glow in range(5, 0, -1):
                alpha = 255 - (glow * 40)
                glow_color = (*theme.NEON_WHITE[:3], alpha)
                
                # Create glow surface
                glow_surf = pygame.Surface((glow * 2, draw_rect.height + 20), pygame.SRCALPHA)
                glow_rect = pygame.Rect(glow, 0, 2, draw_rect.height + 20)
                pygame.draw.rect(glow_surf, glow_color, glow_rect)
                
                # Blit glow
                screen.blit(glow_surf, (x - glow, draw_rect.y - 10))
            
            # Draw main playback line
            pygame.draw.line(screen, theme.NEON_WHITE,
                           (x, draw_rect.y - 10), (x, draw_rect.bottom + 10), 3)
            
            # Draw playback head (triangle)
            head_size = 8
            head_points = [
                (x, draw_rect.y - 15),
                (x - head_size, draw_rect.y - 25),
                (x + head_size, draw_rect.y - 25)
            ]
            pygame.draw.polygon(screen, theme.NEON_WHITE, head_points)
    
    def _draw_loop_markers(self, screen: pygame.Surface, draw_rect: pygame.Rect, theme):
        """Draw enhanced loop start and end markers"""
        # Calculate visible range
        visible_range = 1.0 / self.zoom_level
        start_pos = max(0.0, self.zoom_center - visible_range / 2.0 + self.offset)
        end_pos = min(1.0, start_pos + visible_range)
        
        # Draw loop region highlight
        loop_start_visible = start_pos <= self.loop_start <= end_pos
        loop_end_visible = start_pos <= self.loop_end <= end_pos
        
        if loop_start_visible or loop_end_visible or (self.loop_start < start_pos and self.loop_end > end_pos):
            # Calculate loop region bounds
            loop_start_x = draw_rect.x
            loop_end_x = draw_rect.right
            
            if loop_start_visible:
                relative_start = (self.loop_start - start_pos) / visible_range
                loop_start_x = draw_rect.x + int(relative_start * draw_rect.width)
            
            if loop_end_visible:
                relative_end = (self.loop_end - start_pos) / visible_range
                loop_end_x = draw_rect.x + int(relative_end * draw_rect.width)
            
            # Draw loop region outline (transparent with white edges)
            if loop_end_x > loop_start_x:
                loop_rect = pygame.Rect(loop_start_x, draw_rect.y, loop_end_x - loop_start_x, draw_rect.height)
                pygame.draw.rect(screen, (255, 255, 255, 80), loop_rect, 1)
        
        # Draw loop start marker
        if loop_start_visible:
            relative_start = (self.loop_start - start_pos) / visible_range
            x = draw_rect.x + int(relative_start * draw_rect.width)
            pygame.draw.line(screen, theme.NEON_GREEN,
                           (x, draw_rect.y), (x, draw_rect.bottom), 3)
            
            # Loop start label
            try:
                font = pygame.font.Font(None, 16)
                text = font.render("IN", True, theme.NEON_GREEN)
                screen.blit(text, (x + 5, draw_rect.y + 5))
            except:
                pass
        
        # Draw loop end marker
        if loop_end_visible:
            relative_end = (self.loop_end - start_pos) / visible_range
            x = draw_rect.x + int(relative_end * draw_rect.width)
            pygame.draw.line(screen, theme.NEON_RED,
                           (x, draw_rect.y), (x, draw_rect.bottom), 3)
            
            # Loop end label
            try:
                font = pygame.font.Font(None, 16)
                text = font.render("OUT", True, theme.NEON_RED)
                screen.blit(text, (x + 5, draw_rect.y + 5))
            except:
                pass
    
    def handle_key_down(self, key: int) -> bool:
        """Handle keyboard shortcuts for waveform controls"""
        if key == pygame.K_z:  # Z = zoom in
            self.zoom_in()
            return True
        elif key == pygame.K_x:  # X = zoom out
            self.zoom_out()
            return True
        elif key == pygame.K_c:  # C = reset zoom
            self.reset_zoom()
            return True
        elif key == pygame.K_s:  # S = toggle spectrum
            self.toggle_frequency_spectrum()
            return True
        elif key == pygame.K_g:  # G = toggle beat grid
            self.toggle_beat_grid()
            return True
        elif key == pygame.K_h:  # H = toggle hot cues
            self.toggle_hot_cues()
            return True
        elif key == pygame.K_m:  # M = toggle microphone input
            self.toggle_microphone_input()
            return True
        elif key == pygame.K_n:  # N = toggle microphone mode (waveform/spectrum)
            new_mode = 'spectrum' if self.mic_visualization_mode == 'waveform' else 'waveform'
            self.set_microphone_visualization_mode(new_mode)
            return True
        elif key == pygame.K_l:  # L = toggle live track audio (actual playing music)
            self.toggle_live_track_audio()
            return True
        
        return False
    
    def update_layout(self, new_rect: pygame.Rect):
        """Update component layout when dragged/resized"""
        self.rect = new_rect
        self._invalidate_cache()
        
        # Update linked volume slider if it exists
        if hasattr(self, 'volume_slider') and self.volume_slider:
            # Position volume slider at the right edge of the waveform
            slider_width = self.volume_slider.rect.width
            volume_rect = pygame.Rect(
                new_rect.x + new_rect.width - slider_width,
                new_rect.y + 10,
                slider_width,
                new_rect.height - 20
            )
            self.volume_slider.update_layout(volume_rect)
        
        print(f"Advanced Waveform {self.track_id} moved to {new_rect}")


# Maintain backwards compatibility
WaveformWidget = AdvancedWaveformWidget
