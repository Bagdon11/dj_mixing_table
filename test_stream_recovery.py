#!/usr/bin/env python3
"""
Diagnostic tool to test custom audio player stream health
"""

import time
import sys
import os

# Add src to path
sys.path.append('src')

from src.custom_audio import CustomAudioPlayer

def test_stream_recovery():
    """Test stream recovery after disconnection"""
    
    print("🔍 Testing Custom Audio Stream Recovery...")
    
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
    
    # Test initial play
    print("\n🎵 Testing initial PLAY...")
    if player.play():
        print("✅ Play started")
        print(f"📍 Stream active: {player.is_stream_active()}")
        time.sleep(2)
        print(f"📍 Position: {player.get_position():.1f}s")
    else:
        print("❌ Play failed")
        return
    
    # Test stream health check
    print("\n🔍 Testing stream health...")
    for i in range(5):
        print(f"Check {i+1}: Stream active: {player.is_stream_active()}, Position: {player.get_position():.1f}s")
        time.sleep(1)
    
    # Test seek with recovery
    print("\n🎛️ Testing SEEK with recovery...")
    if player.seek(10.0):
        print("✅ Seek successful")
        print(f"📍 Stream active after seek: {player.is_stream_active()}")
        time.sleep(1)
        print(f"📍 Position: {player.get_position():.1f}s")
    else:
        print("❌ Seek failed")
    
    # Test manual recovery
    print("\n🔄 Testing manual recovery...")
    if player.recover_stream():
        print("✅ Recovery successful")
        print(f"📍 Stream active after recovery: {player.is_stream_active()}")
    else:
        print("❌ Recovery failed")
    
    # Cleanup
    print("\n🧹 Cleaning up...")
    player.cleanup()
    print("✅ Diagnostic complete!")

if __name__ == "__main__":
    test_stream_recovery()