"""
Test script to verify audio playback functionality
"""

import pygame
import time
import sys
import os

# Add src to path
sys.path.append('src')

def test_audio_playback():
    """Test basic audio loading and playback"""
    try:
        print("Initializing pygame...")
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=2048)
        pygame.mixer.init()
        
        # Test loading a simple wav file
        test_file = "assets/sounds/test_tone.wav"
        if not os.path.exists(test_file):
            print(f"Test file {test_file} not found")
            return False
        
        print(f"Loading {test_file}...")
        sound = pygame.mixer.Sound(test_file)
        print(f"Sound loaded successfully, length: {sound.get_length():.2f}s")
        
        print("Playing sound...")
        channel = sound.play()
        
        # Let it play for 2 seconds
        time.sleep(2)
        
        print("Stopping sound...")
        channel.stop()
        
        print("Audio test completed successfully!")
        return True
        
    except Exception as e:
        print(f"Audio test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        pygame.mixer.quit()

if __name__ == "__main__":
    test_audio_playback()