"""
Generate Test Audio Files for DJ Mixing Table

Creates simple test audio files for testing the DJ mixing application.
"""

import numpy as np
import pygame
import os
from scipy.io import wavfile

def generate_test_track(filename, duration=30, bpm=120, frequency=440):
    """Generate a simple test audio track"""
    sample_rate = 44100
    samples = int(sample_rate * duration)
    
    # Generate time array
    t = np.linspace(0, duration, samples, endpoint=False)
    
    # Generate beat pattern based on BPM
    beats_per_second = bpm / 60.0
    beat_frequency = beats_per_second
    
    # Create a simple sine wave with beat modulation
    base_wave = np.sin(2 * np.pi * frequency * t)
    beat_envelope = 0.5 + 0.5 * np.sin(2 * np.pi * beat_frequency * t)
    
    # Add some harmonics for richness
    harmonics = (
        0.5 * np.sin(2 * np.pi * frequency * 2 * t) +
        0.25 * np.sin(2 * np.pi * frequency * 3 * t)
    )
    
    # Combine signals
    audio = (base_wave + harmonics * 0.3) * beat_envelope
    
    # Normalize to 16-bit range
    audio = (audio * 32767 * 0.8).astype(np.int16)
    
    # Make stereo
    stereo_audio = np.column_stack((audio, audio))
    
    # Save as WAV file
    wavfile.write(filename, sample_rate, stereo_audio)
    print(f"Generated test track: {filename} (BPM: {bpm}, Duration: {duration}s)")

def main():
    """Generate test audio files"""
    # Create assets/sounds directory if it doesn't exist
    os.makedirs("assets/sounds", exist_ok=True)
    
    # Generate test tracks with different BPMs
    generate_test_track("assets/sounds/test_track_120bpm.wav", duration=30, bpm=120, frequency=440)
    generate_test_track("assets/sounds/test_track_128bpm.wav", duration=30, bpm=128, frequency=550)
    generate_test_track("assets/sounds/test_track_140bpm.wav", duration=30, bpm=140, frequency=660)
    
    # Generate some one-shot samples
    generate_test_track("assets/sounds/kick.wav", duration=0.5, bpm=120, frequency=60)
    generate_test_track("assets/sounds/snare.wav", duration=0.3, bpm=120, frequency=200)
    generate_test_track("assets/sounds/hihat.wav", duration=0.1, bpm=120, frequency=8000)
    
    print("Test audio files generated successfully!")
    print("You can now load these tracks in the DJ mixing table:")
    print("- Drag and drop files onto the turntables")
    print("- Press '1' to load test_track_120bpm.wav to Track 1")
    print("- Press '2' to load test_track_128bpm.wav to Track 2")

if __name__ == "__main__":
    main()