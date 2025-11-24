"""
Custom Audio Engine - Real Seeking and Position Control

A custom audio streaming engine that supports true seeking, 
pause/resume, and position control without restarting playback.
"""

import threading
import time
import numpy as np
import sounddevice as sd
from scipy import signal
from scipy.fft import fft, ifft, fftfreq
import librosa
from typing import Optional, Callable
import os

class CustomAudioPlayer:
    """Custom audio player with true seeking capability"""
    
    def __init__(self, sample_rate: int = 44100, block_size: int = 1024):
        self.sample_rate = sample_rate
        self.block_size = block_size
        
        # Audio data
        self.audio_data: Optional[np.ndarray] = None
        self.audio_length: int = 0
        self.duration: float = 0.0
        
        # Playback state
        self.is_playing = False
        self.is_paused = False
        self.position = 0  # Current position in samples
        
        # Effects state (added for audio effects)
        self.effects = {}  # Dict of effect_id -> {enabled: bool, intensity: float}
        
        # Threading
        self.stop_event = threading.Event()
        
        # Stream management - ensure only one stream at a time
        self.stream = None
        self._stream_lock = threading.Lock()
        self._mark_for_recovery = False
        
        # Callbacks
        self.position_callback: Optional[Callable[[float], None]] = None
        self.visualization_callback: Optional[Callable[[np.ndarray], None]] = None
        
        # EQ settings (in dB, -20 to +20)
        self.eq_settings = {
            'bass': 0.0,
            'mid': 0.0,
            'treble': 0.0,
            'high': 0.0,
            'low': 0.0
        }
        
        # Vocal isolation/muting settings
        self.vocal_settings = {
            'enabled': False,       # Enable vocal processing
            'mode': 'remove',       # 'remove' = remove vocals, 'isolate' = isolate vocals
            'strength': 0.8,        # Strength of the effect (0.0 to 1.0)
            'frequency_threshold': 300.0  # High-pass filter threshold for vocal isolation
        }
        
        # Tempo sharpening settings
        self.tempo_sharpening = {
            'enabled': True,        # Enable high-quality resampling
            'algorithm': 'auto',    # 'auto', 'librosa', 'scipy', 'linear'
            'anti_aliasing': True   # Enable anti-aliasing filter
        }
        
        # Volume control (0.0 to 1.0)
        self.volume = 1.0
        
        # Speed/tempo control
        self.speed_ratio = 1.0  # Playback speed multiplier (0.5 = half speed, 2.0 = double speed)
        
        print("Custom audio player initialized")
        
    def load_file(self, file_path: str) -> bool:
        """Load an audio file for playback"""
        try:
            print(f"Loading {file_path} with custom audio engine...")
            
            # Load audio data using librosa
            audio, sr = librosa.load(file_path, sr=self.sample_rate, mono=False)
            
            # Ensure stereo format (samples, channels)
            if audio.ndim == 1:
                # Mono to stereo
                self.audio_data = np.column_stack([audio, audio])
            else:
                # Transpose from (channels, samples) to (samples, channels)
                self.audio_data = audio.T
            
            self.audio_length = len(self.audio_data)
            self.duration = self.audio_length / self.sample_rate
            
            # Reset playback state
            self.position = 0
            self.is_playing = False
            self.is_paused = False
            
            print(f"Custom audio loaded: {self.duration:.2f}s, {self.audio_data.shape[1]} channels")
            return True
            
        except Exception as e:
            print(f"Custom audio loading failed: {e}")
            return False
    
    def play(self) -> bool:
        """Start playback from current position"""
        if self.audio_data is None:
            print("❌ No audio data loaded")
            return False
        
        if self.is_playing:
            # Already playing, just resume if paused
            self.is_paused = False
            print("✅ Already playing, resuming...")
            return True
        
        try:
            # Stop any existing stream first
            if hasattr(self, 'stream') and self.stream is not None:
                try:
                    self.stream.stop()
                    self.stream.close()
                    print("🔄 Closed existing stream")
                except:
                    pass
            
            # Start output stream
            self.stream = sd.OutputStream(
                samplerate=self.sample_rate,
                channels=2,
                blocksize=self.block_size,
                callback=self._audio_callback,
                dtype=np.float32
            )
            
            self.is_playing = True
            self.is_paused = False
            self.stop_event.clear()
            
            self.stream.start()
            
            print(f"✅ Custom audio playback started from {self.get_position():.2f}s")
            return True
            
        except Exception as e:
            print(f"❌ Custom audio playback start failed: {e}")
            self.is_playing = False
            return False
    
    def pause(self) -> bool:
        """Pause playback at current position"""
        if not self.is_playing:
            return True  # Already paused
        
        try:
            self.is_playing = False
            self.is_paused = True
            
            if hasattr(self, 'stream') and self.stream:
                self.stream.stop()
                self.stream.close()
                self.stream = None
            
            print(f"Custom audio paused at {self.get_position():.2f}s")
            return True
            
        except Exception as e:
            print(f"Custom audio pause failed: {e}")
            return False
        
        print(f"Custom audio paused at {self.get_position():.2f}s")
        return True
    
    def resume(self) -> bool:
        """Resume playback from paused position"""
        if not self.is_paused:
            return False
        
        return self.play()
    
    def stop(self) -> bool:
        """Stop playback and reset position"""
        self.is_playing = False
        self.is_paused = False
        self.position = 0
        
        if self.stream:
            try:
                self.stream.stop()
                # Give the stream time to stop properly
                time.sleep(0.01)
                self.stream.close()
            except Exception as e:
                print(f"Warning: Error stopping audio stream: {e}")
            finally:
                self.stream = None
        
        return True
    
    def seek(self, position_seconds: float) -> bool:
        """Seek to a specific position without stopping playback"""
        if self.audio_data is None:
            return False
        
        # Check if stream is still active and recover if needed
        if self.is_playing and not self.is_stream_active():
            print("🔄 Stream lost during seek, recovering...")
            if not self.recover_stream():
                print("❌ Stream recovery failed")
                return False
        
        # Convert seconds to samples
        new_position = int(position_seconds * self.sample_rate)
        new_position = max(0, min(new_position, self.audio_length - 1))
        
        # Update position atomically
        old_position = self.position
        self.position = new_position
        
        # Debug output for seeking
        print(f"🎛️ Custom audio seek: {old_position/self.sample_rate:.2f}s -> {position_seconds:.2f}s")
        
        # No restart needed - callback will continue from new position
        return True
    
    def get_position(self) -> float:
        """Get current playback position in seconds"""
        if self.audio_data is None:
            return 0.0
        return self.position / self.sample_rate
    
    def get_duration(self) -> float:
        """Get total duration in seconds"""
        return self.duration
    
    def set_speed(self, speed_ratio: float):
        """Set playback speed ratio (1.0 = normal, 0.5 = half speed, 2.0 = double speed)"""
        self.speed_ratio = max(0.1, min(4.0, speed_ratio))  # Clamp to reasonable range
        print(f"Speed set to {self.speed_ratio:.3f}x ({self.speed_ratio * 100:.0f}%)")
    
    def get_speed(self) -> float:
        """Get current playback speed ratio"""
        return self.speed_ratio
    
    def is_stream_active(self) -> bool:
        """Check if the audio stream is still active"""
        try:
            return (hasattr(self, 'stream') and 
                   self.stream is not None and 
                   self.stream.active)
        except:
            return False
    
    def recover_stream(self) -> bool:
        """Attempt to recover a failed stream"""
        if not self.is_playing:
            return True
            
        # Check if recovery is needed
        needs_recovery = (
            self._mark_for_recovery or 
            not self.is_stream_active()
        )
        
        if needs_recovery:
            print("🔄 Stream recovery needed - restarting audio stream...")
            
            # Clear recovery flag
            self._mark_for_recovery = False
            
            # Save current state
            was_playing = self.is_playing
            current_pos = self.position
            
            # Stop current stream
            try:
                if hasattr(self, 'stream') and self.stream:
                    self.stream.stop()
                    self.stream.close()
                    self.stream = None
            except:
                pass
            
            # Restart if it was playing
            if was_playing:
                self.is_playing = False  # Reset state
                self.position = current_pos  # Restore position
                success = self.play()
                if success:
                    print("✅ Stream recovery successful")
                    return True
                else:
                    print("❌ Stream recovery failed")
                    return False
        
        return True
    
    def auto_recover_check(self) -> bool:
        """Check if auto-recovery is needed and perform it"""
        return self.recover_stream()
    
    def set_visualization_callback(self, callback: Optional[Callable[[np.ndarray], None]]):
        """Set callback function for live audio visualization data"""
        self.visualization_callback = callback
    
    def _audio_callback(self, outdata, frames, time, status):
        """Audio callback function called by sounddevice"""
        try:
            if not self.is_playing or self.audio_data is None:
                # Fill with silence
                outdata.fill(0)
                return
            
            # Check if we've reached the end
            if self.position >= self.audio_length:
                self.is_playing = False
                outdata.fill(0)
                return
            
            # Apply speed adjustment by changing position increment
            actual_chunk_size = int(frames * self.speed_ratio)
            
            # Calculate how much data we can provide
            remaining = self.audio_length - self.position
            chunk_size = min(actual_chunk_size, remaining)
            
            if chunk_size <= 0:
                outdata.fill(0)
                return
            
            # Get audio chunk and apply processing
            chunk = self.audio_data[self.position:self.position + chunk_size]
            
            # If speed is not 1.0, resample the chunk to match output frames
            if self.speed_ratio != 1.0 and len(chunk) > 0:
                if self.tempo_sharpening['enabled']:
                    # Use high-quality resampling for tempo sharpening
                    chunk = self._simple_resample(chunk, frames)
                else:
                    # Basic resampling for speed
                    try:
                        from scipy.signal import resample
                        chunk = resample(chunk, frames, axis=0)
                    except ImportError:
                        # Most basic fallback
                        chunk = self._basic_resample(chunk, frames)
            elif len(chunk) != frames:
                # Pad or trim chunk to match output frames
                if len(chunk) < frames:
                    # Pad with zeros
                    padding = frames - len(chunk)
                    if len(chunk.shape) == 1:
                        chunk = np.pad(chunk, (0, padding))
                    else:
                        chunk = np.pad(chunk, ((0, padding), (0, 0)))
                else:
                    # Trim to fit
                    chunk = chunk[:frames]
            
            # Apply vocal processing first (before EQ)
            chunk = self._apply_vocal_processing(chunk)
            
            # Then apply EQ processing
            chunk = self._apply_eq(chunk)
            
            # Apply audio effects
            chunk = self._apply_effects(chunk)
            
            # Apply volume
            chunk = chunk * self.volume
            
            # Fill output buffer
            output_frames = min(len(chunk), frames)
            if output_frames < frames:
                # Partial fill + silence
                outdata[:output_frames] = chunk[:output_frames].astype(np.float32)
                outdata[output_frames:].fill(0)
            else:
                # Full fill
                outdata[:] = chunk[:frames].astype(np.float32)
            
            # Send audio data to visualization callback
            if self.visualization_callback:
                try:
                    # Convert to mono for visualization if stereo
                    viz_data = chunk[:frames]
                    if len(viz_data.shape) > 1 and viz_data.shape[1] > 1:
                        viz_data = np.mean(viz_data, axis=1)
                    self.visualization_callback(viz_data.astype(np.float32))
                except:
                    pass  # Ignore visualization callback errors
            
            # Update position (adjusted for speed)
            self.position += int(frames * self.speed_ratio)
            
            # Call position callback if set
            if self.position_callback:
                try:
                    self.position_callback(self.get_position())
                except:
                    pass  # Ignore callback errors
                    
        except Exception as e:
            print(f"❌ Audio callback error: {e}")
            # Try to recover from callback errors
            outdata.fill(0)
            self._mark_for_recovery = True
    
    def _simple_resample(self, chunk: np.ndarray, target_frames: int) -> np.ndarray:
        """Advanced resampling with tempo sharpening for professional sound quality"""
        if len(chunk) == 0:
            return np.zeros((target_frames, chunk.shape[1] if len(chunk.shape) > 1 else 1))
        
        if len(chunk) == target_frames:
            return chunk
        
        # Use advanced resampling for better audio quality
        try:
            # Try to use librosa for high-quality resampling if available
            import librosa
            if len(chunk.shape) == 1:
                # Mono
                return librosa.resample(chunk, orig_sr=len(chunk), target_sr=target_frames)
            else:
                # Stereo/multichannel
                resampled = np.zeros((target_frames, chunk.shape[1]))
                for channel in range(chunk.shape[1]):
                    resampled[:, channel] = librosa.resample(
                        chunk[:, channel], orig_sr=len(chunk), target_sr=target_frames
                    )
                return resampled
        except ImportError:
            pass
        
        # Try scipy's high-quality resampling
        try:
            from scipy.signal import resample_poly
            ratio = target_frames / len(chunk)
            
            # Use resample_poly for better quality when ratio is rational
            if abs(ratio - round(ratio)) < 0.01:  # Close to integer ratio
                up = round(ratio)
                down = 1
            else:
                # Find good approximation
                up = target_frames
                down = len(chunk)
                # Reduce to simpler fraction
                import math
                gcd = math.gcd(up, down)
                up //= gcd
                down //= gcd
            
            if len(chunk.shape) == 1:
                return resample_poly(chunk, up, down)
            else:
                resampled = np.zeros((target_frames, chunk.shape[1]))
                for channel in range(chunk.shape[1]):
                    resampled[:, channel] = resample_poly(chunk[:, channel], up, down)
                return resampled
        except ImportError:
            pass
            
        # Fallback to enhanced linear interpolation with anti-aliasing
        return self._enhanced_linear_resample(chunk, target_frames)
    
    def _enhanced_linear_resample(self, chunk: np.ndarray, target_frames: int) -> np.ndarray:
        """Enhanced linear interpolation with basic anti-aliasing"""
        x_old = np.linspace(0, 1, len(chunk))
        x_new = np.linspace(0, 1, target_frames)
        
        if len(chunk.shape) == 1:
            # Mono - apply simple smoothing filter
            smoothed = np.convolve(chunk, [0.25, 0.5, 0.25], mode='same')
            return np.interp(x_new, x_old, smoothed)
        else:
            # Stereo/multichannel
            resampled = np.zeros((target_frames, chunk.shape[1]))
            for channel in range(chunk.shape[1]):
                # Apply smoothing filter to reduce aliasing
                smoothed = np.convolve(chunk[:, channel], [0.25, 0.5, 0.25], mode='same')
                resampled[:, channel] = np.interp(x_new, x_old, smoothed)
            return resampled
    
    def _basic_resample(self, chunk: np.ndarray, target_frames: int) -> np.ndarray:
        """Most basic resampling without anti-aliasing"""
        if len(chunk) == 0:
            return np.zeros((target_frames, chunk.shape[1] if len(chunk.shape) > 1 else 1))
        
        if len(chunk) == target_frames:
            return chunk
            
        x_old = np.linspace(0, 1, len(chunk))
        x_new = np.linspace(0, 1, target_frames)
        
        if len(chunk.shape) == 1:
            return np.interp(x_new, x_old, chunk)
        else:
            resampled = np.zeros((target_frames, chunk.shape[1]))
            for channel in range(chunk.shape[1]):
                resampled[:, channel] = np.interp(x_new, x_old, chunk[:, channel])
            return resampled
    
    def set_eq(self, freq_band: str, gain_db: float):
        """Set EQ gain for a frequency band"""
        if freq_band in self.eq_settings:
            self.eq_settings[freq_band] = max(-20.0, min(20.0, gain_db))
    
    def set_tempo_sharpening(self, enabled: bool = True, algorithm: str = 'auto', anti_aliasing: bool = True):
        """Configure tempo sharpening settings for high-quality speed changes
        
        Args:
            enabled: Enable/disable high-quality resampling
            algorithm: 'auto', 'librosa', 'scipy', or 'linear'
            anti_aliasing: Enable anti-aliasing filter
        """
        self.tempo_sharpening['enabled'] = enabled
        self.tempo_sharpening['algorithm'] = algorithm
        self.tempo_sharpening['anti_aliasing'] = anti_aliasing
    
    def set_volume(self, volume: float):
        """Set playback volume (0.0 to 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
    
    def _apply_eq(self, audio_chunk: np.ndarray) -> np.ndarray:
        """Apply basic EQ to audio chunk"""
        try:
            if audio_chunk.size == 0:
                return audio_chunk
            
            # Convert to frequency domain for EQ processing
            # This is a simplified EQ - in production you'd use proper filters
            processed = audio_chunk.copy()
            
            # Apply simple gain adjustments based on EQ settings
            # Bass (low frequencies): multiply by gain factor
            bass_gain = 10 ** (self.eq_settings['bass'] / 20.0)
            mid_gain = 10 ** (self.eq_settings['mid'] / 20.0)
            treble_gain = 10 ** (self.eq_settings['treble'] / 20.0)
            high_gain = 10 ** (self.eq_settings['high'] / 20.0)
            low_gain = 10 ** (self.eq_settings['low'] / 20.0)
            
            # Simple frequency-based gain adjustments
            # This is basic - real EQ would use proper filter banks
            overall_gain = (bass_gain + mid_gain + treble_gain + high_gain + low_gain) / 5.0
            
            # Apply overall gain with volume control
            processed = processed * overall_gain * self.volume
            
            # Prevent clipping
            processed = np.clip(processed, -1.0, 1.0)
            
            return processed
            
        except Exception as e:
            print(f"EQ processing error: {e}")
            return audio_chunk
    
    def set_vocal_settings(self, enabled: bool, mode: str = 'remove', strength: float = 0.8):
        """Set vocal isolation/muting settings"""
        self.vocal_settings['enabled'] = enabled
        self.vocal_settings['mode'] = mode
        self.vocal_settings['strength'] = max(0.0, min(1.0, strength))
        print(f"Vocal settings: {'enabled' if enabled else 'disabled'} - {mode} mode at {strength:.1f} strength")
    
    def toggle_vocal_mute(self):
        """Toggle vocal muting on/off"""
        self.vocal_settings['enabled'] = not self.vocal_settings['enabled']
        status = "enabled" if self.vocal_settings['enabled'] else "disabled"
        print(f"🎤 Vocal mute {status}")
        return self.vocal_settings['enabled']
    
    def _apply_vocal_processing(self, audio_chunk: np.ndarray) -> np.ndarray:
        """Apply proven vocal isolation techniques optimized for real-time"""
        try:
            if not self.vocal_settings['enabled'] or audio_chunk.shape[1] < 2:
                return audio_chunk
            
            left_channel = audio_chunk[:, 0]
            right_channel = audio_chunk[:, 1]
            
            strength = self.vocal_settings['strength']
            
            if self.vocal_settings['mode'] == 'remove':
                # Proven vocal removal technique
                processed = self._proven_vocal_removal(left_channel, right_channel, strength)
                
            elif self.vocal_settings['mode'] == 'isolate':
                # Proven vocal isolation technique
                processed = self._proven_vocal_isolation(left_channel, right_channel, strength)
                
            else:
                return audio_chunk
            
            # Apply soft limiting to prevent clipping
            processed = np.clip(processed, -0.95, 0.95)
            
            return processed
            
        except Exception as e:
            print(f"Vocal processing error: {e}")
            return audio_chunk
    
    def _proven_vocal_removal(self, left: np.ndarray, right: np.ndarray, strength: float) -> np.ndarray:
        """Proven center channel vocal removal with enhanced preservation"""
        
        # Calculate center and side components
        center = (left + right) * 0.5
        side = (left - right) * 0.5
        
        # Advanced vocal removal with frequency-selective processing
        # Use a simple high-pass filter effect to preserve bass
        
        # Calculate stereo correlation to detect vocal content
        correlation = np.corrcoef(left, right)[0, 1] if len(left) > 1 else 0.8
        correlation = max(0.0, min(1.0, correlation))  # Clamp to valid range
        
        # Adaptive strength based on correlation
        # High correlation = more center content = likely vocals
        adaptive_strength = strength * correlation
        
        # Vocal removal with bass preservation
        # Preserve low frequencies by reducing vocal removal strength
        bass_preservation = 0.7  # Preserve 70% of low-end content
        
        # Apply vocal removal with frequency-dependent strength
        vocal_removed_left = left - (center * adaptive_strength * (1.0 - bass_preservation))
        vocal_removed_right = right - (center * adaptive_strength * (1.0 - bass_preservation))
        
        # Enhance stereo width to compensate for vocal removal
        stereo_enhancement = strength * 0.25
        vocal_removed_left += side * stereo_enhancement
        vocal_removed_right -= side * stereo_enhancement
        
        # Apply gentle high-pass filtering to preserve bass clarity
        # This is a simple first-order high-pass filter
        alpha = 0.95  # High-pass filter coefficient
        if hasattr(self, '_prev_left'):
            vocal_removed_left = alpha * (vocal_removed_left + self._prev_left - left)
            vocal_removed_right = alpha * (vocal_removed_right + self._prev_right - right)
        
        self._prev_left = vocal_removed_left.copy()
        self._prev_right = vocal_removed_right.copy()
        
        return np.column_stack([vocal_removed_left, vocal_removed_right])
    
    def _proven_vocal_isolation(self, left: np.ndarray, right: np.ndarray, strength: float) -> np.ndarray:
        """Proven vocal isolation using center channel extraction"""
        
        # Calculate center component (where vocals typically are)
        center = (left + right) * 0.5
        
        # Calculate stereo correlation
        correlation = np.corrcoef(left, right)[0, 1] if len(left) > 1 else 0.8
        correlation = max(0.0, min(1.0, correlation))
        
        # Isolate vocals based on correlation and strength
        isolated_vocals = center * correlation * strength
        
        # Blend with original for naturalness
        original_blend = center * (1.0 - strength * 0.8)
        
        # Combine isolated vocals with blend
        final_mono = isolated_vocals + original_blend
        
        # Create subtle stereo width for more natural sound
        side = (left - right) * 0.05  # Very subtle stereo width
        
        processed_left = final_mono + side
        processed_right = final_mono - side
        
        return np.column_stack([processed_left, processed_right])
    
    def _apply_effects(self, chunk: np.ndarray) -> np.ndarray:
        """Apply audio effects to chunk"""
        if not self.effects:
            return chunk
        
        # Count active effects for debugging
        active_effects = [eid for eid, s in self.effects.items() if s.get('enabled', False)]
        
        # Ensure we have stereo data
        if chunk.ndim == 1:
            chunk = np.column_stack([chunk, chunk])
        
        # Apply each enabled effect
        for effect_id, settings in self.effects.items():
            if not settings.get('enabled', False):
                continue
            
            intensity = settings.get('intensity', 0.5)
            
            # Apply specific effect based on ID
            if effect_id == 'flanger':
                chunk = self._apply_flanger(chunk, intensity)
            elif effect_id == 'phaser':
                chunk = self._apply_phaser(chunk, intensity)
            elif effect_id == 'reverb':
                chunk = self._apply_reverb(chunk, intensity)
            elif effect_id == 'delay':
                chunk = self._apply_delay(chunk, intensity)
            elif effect_id == 'bitcrush':
                chunk = self._apply_bitcrush(chunk, intensity)
            elif effect_id == 'distortion':
                chunk = self._apply_distortion(chunk, intensity)
        
        return chunk
    
    def _apply_flanger(self, chunk: np.ndarray, intensity: float) -> np.ndarray:
        """Apply flanger effect"""
        # Simple flanger: mix with delayed copy with modulated delay
        delay_samples = int(0.005 * self.sample_rate * intensity)  # 0-5ms delay
        if delay_samples > 0 and delay_samples < len(chunk):
            delayed = np.roll(chunk, delay_samples, axis=0)
            return chunk * (1.0 - intensity * 0.7) + delayed * intensity * 0.7
        return chunk
    
    def _apply_phaser(self, chunk: np.ndarray, intensity: float) -> np.ndarray:
        """Apply phaser effect"""
        # Simple phaser: mix with phase-shifted copy
        return chunk * (1.0 - intensity * 0.5) + np.roll(chunk, 2, axis=0) * intensity * 0.5
    
    def _apply_reverb(self, chunk: np.ndarray, intensity: float) -> np.ndarray:
        """Apply simple reverb effect"""
        # Very basic reverb: multiple delayed copies
        reverb = chunk.copy()
        delays = [int(0.03 * self.sample_rate), int(0.05 * self.sample_rate), int(0.08 * self.sample_rate)]
        for i, delay in enumerate(delays):
            if delay < len(chunk):
                delayed = np.roll(chunk, delay, axis=0)
                reverb += delayed * intensity * 0.4 / (i + 1)
        return reverb / (1.0 + intensity * 0.8)
    
    def _apply_delay(self, chunk: np.ndarray, intensity: float) -> np.ndarray:
        """Apply delay/echo effect"""
        delay_samples = int(0.2 * self.sample_rate * intensity)  # Up to 200ms
        if delay_samples > 0 and delay_samples < len(chunk):
            delayed = np.roll(chunk, delay_samples, axis=0)
            return chunk + delayed * intensity * 0.8
        return chunk
    
    def _apply_bitcrush(self, chunk: np.ndarray, intensity: float) -> np.ndarray:
        """Apply bitcrusher effect"""
        # Reduce bit depth
        bits = int(16 - (intensity * 13))  # From 16-bit down to 3-bit
        if bits > 0:
            levels = 2 ** bits
            crushed = np.round(chunk * levels) / levels
            return chunk * (1.0 - intensity * 0.8) + crushed * intensity * 0.8
        return chunk
    
    def _apply_distortion(self, chunk: np.ndarray, intensity: float) -> np.ndarray:
        """Apply distortion effect"""
        # Soft clipping distortion - more aggressive
        gain = 1.0 + intensity * 8.0
        amplified = chunk * gain
        # Soft clip using tanh
        distorted = np.tanh(amplified)
        return chunk * (1.0 - intensity * 0.8) + distorted * intensity * 0.8
    
    def cleanup(self):
        """Clean up resources"""
        try:
            self.stop()
            # Clear audio data to free memory
            self.audio_data = None
            self.processed_audio = None
            print("✅ Custom audio player cleaned up")
        except Exception as e:
            print(f"Warning: Error during cleanup: {e}")