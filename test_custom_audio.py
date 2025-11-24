#!/usr/bin/env python3
"""
Test Custom Audio Player functionality independently
"""

import time
import sys
import os

# Add src to path
sys.path.append('src')

from src.custom_audio import CustomAudioPlayer

def test_custom_audio():
    """Test the custom audio player seeking and pause/resume"""
    
    print("🎵 Testing Custom Audio Player...")
    
    # Create player
    player = CustomAudioPlayer()
    
    # Look for test audio
    test_files = [
        "C:/Users/steve/Downloads/Netsky - Memory Lane.mp3",
        "assets/sounds/test_tone.wav"
    ]
    
    audio_file = None
    for file_path in test_files:
        if os.path.exists(file_path):
            audio_file = file_path
            break
    
    if not audio_file:
        print("❌ No test audio files found")
        return
    
    print(f"📁 Loading: {audio_file}")
    
    # Load audio
    if not player.load_file(audio_file):
        print("❌ Failed to load audio file")
        return
    
    print(f"✅ Loaded: {player.get_duration():.1f}s duration")
    
    # Test play
    print("\n🎵 Testing PLAY...")
    if player.play():
        print("✅ Play started")
        time.sleep(2)
        print(f"📍 Position: {player.get_position():.1f}s")
    else:
        print("❌ Play failed")
        return
    
    # Test seek
    print("\n🎛️ Testing SEEK to 10s...")
    if player.seek(10.0):
        print("✅ Seek successful")
        time.sleep(1)
        print(f"📍 Position: {player.get_position():.1f}s")
    else:
        print("❌ Seek failed")
    
    # Test pause
    print("\n⏸️ Testing PAUSE...")
    if player.pause():
        print("✅ Pause successful")
        pause_pos = player.get_position()
        print(f"📍 Paused at: {pause_pos:.1f}s")
        time.sleep(2)
        print(f"📍 Still at: {player.get_position():.1f}s")
    else:
        print("❌ Pause failed")
    
    # Test resume
    print("\n▶️ Testing RESUME...")
    if player.play():
        print("✅ Resume successful")
        time.sleep(1)
        print(f"📍 Position: {player.get_position():.1f}s")
    else:
        print("❌ Resume failed")
    
    # Test multiple seeks
    print("\n🎛️ Testing MULTIPLE SEEKS...")
    for seek_pos in [20, 30, 15, 25]:
        if player.seek(seek_pos):
            print(f"✅ Seek to {seek_pos}s: Position {player.get_position():.1f}s")
            time.sleep(0.5)
        else:
            print(f"❌ Seek to {seek_pos}s failed")
    
    # Cleanup
    print("\n🧹 Cleaning up...")
    player.cleanup()
    print("✅ Test complete!")

if __name__ == "__main__":
    test_custom_audio()