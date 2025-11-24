"""
Simple Test Audio Generator - Create basic WAV files for testing
"""

import numpy as np
from scipy.io import wavfile
import os

# Create test directory
os.makedirs("assets/sounds", exist_ok=True)

# Generate a simple 5-second 440Hz tone
sample_rate = 44100
duration = 5
t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)

# Create a simple sine wave
frequency = 440  # A4 note
audio = np.sin(2 * np.pi * frequency * t)

# Normalize and convert to 16-bit
audio = (audio * 32767 * 0.5).astype(np.int16)

# Make stereo
stereo_audio = np.column_stack((audio, audio))

# Save the file
wavfile.write("assets/sounds/test_tone.wav", sample_rate, stereo_audio)
print("Generated test_tone.wav")

# Create a second test file with different frequency
frequency2 = 523  # C5 note
audio2 = np.sin(2 * np.pi * frequency2 * t)
audio2 = (audio2 * 32767 * 0.5).astype(np.int16)
stereo_audio2 = np.column_stack((audio2, audio2))
wavfile.write("assets/sounds/test_tone2.wav", sample_rate, stereo_audio2)
print("Generated test_tone2.wav")

print("Test audio files created successfully!")
print("You can now test the DJ mixing table with these files.")