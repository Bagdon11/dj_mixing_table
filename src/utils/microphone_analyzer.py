"""
Real-time Microphone Audio Analyzer

Provides real-time microphone input analysis for live waveform visualization,
similar to the HTML waveform visualizer but integrated into the DJ mixer.
"""

import pyaudio
import numpy as np
import threading
import time
from typing import Optional, Callable, Dict, Any
import queue


class MicrophoneAnalyzer:
    """Real-time microphone input analyzer for live waveform visualization"""
    
    def __init__(self, sample_rate: int = 44100, chunk_size: int = 1024):
        """Initialize the microphone analyzer"""
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.channels = 1  # Mono input
        self.format = pyaudio.paFloat32
        
        # Audio stream objects
        self.audio_interface = None
        self.stream = None
        self.is_recording = False
        self.is_analyzing = False
        
        # Analysis data
        self.audio_buffer = queue.Queue(maxsize=100)  # Buffer for audio chunks
        self.current_waveform = np.zeros(chunk_size)
        self.frequency_data = np.zeros(chunk_size // 2)
        self.bass_energy = 0.0
        self.mid_energy = 0.0
        self.high_energy = 0.0
        self.peak_amplitude = 0.0
        self.rms_amplitude = 0.0
        
        # Threading
        self.analysis_thread = None
        self.stop_analysis = False
        
        # Visualization data for waveform component
        self.visualization_data = {
            'waveform': np.zeros(2048),  # Larger buffer for smooth visualization
            'fft_data': np.zeros(1024),
            'frequency_bands': {
                'bass': np.zeros(256),
                'mid': np.zeros(256), 
                'high': np.zeros(256)
            },
            'peak_level': 0.0,
            'rms_level': 0.0,
            'is_active': False
        }
        
        # Smoothing for visualization
        self.smoothing_factor = 0.7
        
        print("🎤 Microphone analyzer initialized")
    
    def initialize_audio(self) -> bool:
        """Initialize PyAudio interface"""
        try:
            self.audio_interface = pyaudio.PyAudio()
            
            # List available input devices for debugging
            print("🎤 Available audio input devices:")
            for i in range(self.audio_interface.get_device_count()):
                info = self.audio_interface.get_device_info_by_index(i)
                if info['maxInputChannels'] > 0:
                    print(f"  Device {i}: {info['name']} (Channels: {info['maxInputChannels']})")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize audio interface: {e}")
            return False
    
    def start_recording(self) -> bool:
        """Start microphone recording and analysis"""
        try:
            if not self.audio_interface:
                if not self.initialize_audio():
                    return False
            
            # Open audio stream
            self.stream = self.audio_interface.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback
            )
            
            # Start the stream
            self.stream.start_stream()
            self.is_recording = True
            
            # Start analysis thread
            self.stop_analysis = False
            self.analysis_thread = threading.Thread(target=self._analysis_loop)
            self.analysis_thread.daemon = True
            self.analysis_thread.start()
            self.is_analyzing = True
            
            print("🎤 Microphone recording started")
            return True
            
        except Exception as e:
            print(f"❌ Failed to start microphone recording: {e}")
            return False
    
    def stop_recording(self):
        """Stop microphone recording and analysis"""
        try:
            self.is_recording = False
            self.stop_analysis = True
            
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
                self.stream = None
            
            if self.analysis_thread:
                self.analysis_thread.join(timeout=1.0)
                self.analysis_thread = None
            
            self.is_analyzing = False
            self.visualization_data['is_active'] = False
            
            print("🎤 Microphone recording stopped")
            
        except Exception as e:
            print(f"❌ Error stopping microphone recording: {e}")
    
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """PyAudio callback for incoming audio data"""
        try:
            # Convert audio data to numpy array
            audio_data = np.frombuffer(in_data, dtype=np.float32)
            
            # Add to buffer for analysis
            if not self.audio_buffer.full():
                self.audio_buffer.put(audio_data.copy())
            
            return (None, pyaudio.paContinue)
            
        except Exception as e:
            print(f"❌ Audio callback error: {e}")
            return (None, pyaudio.paComplete)
    
    def _analysis_loop(self):
        """Main analysis loop running in separate thread"""
        print("🎤 Analysis thread started")
        
        while not self.stop_analysis:
            try:
                # Get audio data from buffer (non-blocking)
                audio_chunk = self.audio_buffer.get(timeout=0.1)
                
                # Perform real-time analysis
                self._analyze_audio_chunk(audio_chunk)
                
                # Mark buffer task as done
                self.audio_buffer.task_done()
                
            except queue.Empty:
                # No audio data available, continue
                continue
            except Exception as e:
                print(f"❌ Analysis loop error: {e}")
                time.sleep(0.01)
        
        print("🎤 Analysis thread stopped")
    
    def _analyze_audio_chunk(self, audio_data: np.ndarray):
        """Analyze a chunk of audio data"""
        try:
            # Update waveform data (with smoothing)
            if len(audio_data) == self.chunk_size:
                self.current_waveform = audio_data.copy()
                
                # Extend waveform for visualization (interpolate to larger size)
                extended_waveform = np.interp(
                    np.linspace(0, len(audio_data) - 1, 2048),
                    np.arange(len(audio_data)),
                    audio_data
                )
                
                # Apply smoothing
                self.visualization_data['waveform'] = (
                    self.smoothing_factor * self.visualization_data['waveform'] +
                    (1 - self.smoothing_factor) * extended_waveform
                )
            
            # Calculate amplitude measures
            self.peak_amplitude = np.max(np.abs(audio_data))
            self.rms_amplitude = np.sqrt(np.mean(audio_data ** 2))
            
            # Apply smoothing to amplitude measures
            self.visualization_data['peak_level'] = (
                self.smoothing_factor * self.visualization_data['peak_level'] +
                (1 - self.smoothing_factor) * self.peak_amplitude
            )
            self.visualization_data['rms_level'] = (
                self.smoothing_factor * self.visualization_data['rms_level'] +
                (1 - self.smoothing_factor) * self.rms_amplitude
            )
            
            # Perform FFT analysis
            if len(audio_data) >= self.chunk_size:
                # Apply window function to reduce spectral leakage
                windowed_data = audio_data * np.hanning(len(audio_data))
                
                # Perform FFT
                fft_data = np.fft.rfft(windowed_data)
                magnitude_spectrum = np.abs(fft_data)
                
                # Frequency bins
                freqs = np.fft.rfftfreq(len(windowed_data), 1/self.sample_rate)
                
                # Normalize FFT data
                if len(magnitude_spectrum) > 0:
                    magnitude_spectrum = magnitude_spectrum / np.max(magnitude_spectrum + 1e-10)
                
                # Store FFT data for visualization (resize to consistent size)
                if len(magnitude_spectrum) >= 1024:
                    self.visualization_data['fft_data'] = magnitude_spectrum[:1024]
                else:
                    # Pad with zeros if too small
                    padded_fft = np.zeros(1024)
                    padded_fft[:len(magnitude_spectrum)] = magnitude_spectrum
                    self.visualization_data['fft_data'] = padded_fft
                
                # Calculate frequency band energies
                self._calculate_frequency_bands(magnitude_spectrum, freqs)
            
            # Mark as active
            self.visualization_data['is_active'] = True
            
        except Exception as e:
            print(f"❌ Audio analysis error: {e}")
    
    def _calculate_frequency_bands(self, magnitude_spectrum: np.ndarray, freqs: np.ndarray):
        """Calculate energy in different frequency bands"""
        try:
            # Define frequency ranges
            bass_mask = (freqs >= 20) & (freqs <= 250)      # Bass: 20-250 Hz
            mid_mask = (freqs > 250) & (freqs <= 4000)      # Mid: 250-4000 Hz  
            high_mask = (freqs > 4000) & (freqs <= 20000)   # High: 4-20 kHz
            
            # Calculate energies
            self.bass_energy = np.mean(magnitude_spectrum[bass_mask]) if np.any(bass_mask) else 0.0
            self.mid_energy = np.mean(magnitude_spectrum[mid_mask]) if np.any(mid_mask) else 0.0
            self.high_energy = np.mean(magnitude_spectrum[high_mask]) if np.any(high_mask) else 0.0
            
            # Create frequency band arrays for visualization
            bass_indices = np.where(bass_mask)[0]
            mid_indices = np.where(mid_mask)[0]
            high_indices = np.where(high_mask)[0]
            
            # Resize band data for consistent visualization
            if len(bass_indices) > 0:
                bass_data = magnitude_spectrum[bass_indices]
                self.visualization_data['frequency_bands']['bass'] = np.interp(
                    np.linspace(0, len(bass_data) - 1, 256),
                    np.arange(len(bass_data)),
                    bass_data
                )
            
            if len(mid_indices) > 0:
                mid_data = magnitude_spectrum[mid_indices]
                self.visualization_data['frequency_bands']['mid'] = np.interp(
                    np.linspace(0, len(mid_data) - 1, 256),
                    np.arange(len(mid_data)),
                    mid_data
                )
            
            if len(high_indices) > 0:
                high_data = magnitude_spectrum[high_indices]
                self.visualization_data['frequency_bands']['high'] = np.interp(
                    np.linspace(0, len(high_data) - 1, 256),
                    np.arange(len(high_data)),
                    high_data
                )
            
        except Exception as e:
            print(f"❌ Frequency band calculation error: {e}")
    
    def get_visualization_data(self) -> Dict[str, Any]:
        """Get current visualization data for waveform component"""
        return self.visualization_data.copy()
    
    def is_active(self) -> bool:
        """Check if microphone is actively recording and analyzing"""
        return self.is_recording and self.is_analyzing
    
    def get_peak_level(self) -> float:
        """Get current peak level (0.0 to 1.0)"""
        return self.visualization_data['peak_level']
    
    def get_rms_level(self) -> float:
        """Get current RMS level (0.0 to 1.0)"""
        return self.visualization_data['rms_level']
    
    def get_frequency_energies(self) -> Dict[str, float]:
        """Get current frequency band energies"""
        return {
            'bass': self.bass_energy,
            'mid': self.mid_energy,
            'high': self.high_energy
        }
    
    def cleanup(self):
        """Clean up microphone analyzer resources"""
        try:
            self.stop_recording()
            
            if self.audio_interface:
                self.audio_interface.terminate()
                self.audio_interface = None
            
            print("🎤 Microphone analyzer cleaned up")
            
        except Exception as e:
            print(f"❌ Cleanup error: {e}")


# Global microphone analyzer instance
_global_mic_analyzer = None


def get_microphone_analyzer() -> MicrophoneAnalyzer:
    """Get global microphone analyzer instance"""
    global _global_mic_analyzer
    if _global_mic_analyzer is None:
        _global_mic_analyzer = MicrophoneAnalyzer()
    return _global_mic_analyzer


def cleanup_microphone_analyzer():
    """Clean up global microphone analyzer"""
    global _global_mic_analyzer
    if _global_mic_analyzer:
        _global_mic_analyzer.cleanup()
        _global_mic_analyzer = None