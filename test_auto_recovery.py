#!/usr/bin/env python3
"""
Test the automatic stream recovery system
"""

import time
import sys
import os

# Add src to path
sys.path.append('src')

from src.custom_audio import CustomAudioPlayer

def test_auto_recovery():
    """Test automatic stream recovery"""
    
    print("🔄 Testing Automatic Stream Recovery System...")
    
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
    else:
        print("❌ Play failed")
        return
    
    # Test auto-recovery during play
    print("\n🔄 Testing auto-recovery checks during playback...")
    for i in range(10):
        recovery_result = player.auto_recover_check()
        position = player.get_position()
        stream_active = player.is_stream_active()
        
        print(f"Check {i+1}: Recovery OK: {recovery_result}, Stream: {stream_active}, Pos: {position:.1f}s")
        time.sleep(1)
    
    # Test seek with auto-recovery
    print("\n🎛️ Testing SEEK with auto-recovery...")
    seek_positions = [10.0, 20.0, 15.0, 30.0]
    for pos in seek_positions:
        # Check recovery before seek
        player.auto_recover_check()
        
        if player.seek(pos):
            print(f"✅ Seek to {pos}s successful")
            time.sleep(0.5)
        else:
            print(f"❌ Seek to {pos}s failed")
    
    # Test manual recovery trigger
    print("\n🔄 Testing manual recovery trigger...")
    player._mark_for_recovery = True  # Simulate error condition
    
    recovery_result = player.auto_recover_check()
    if recovery_result:
        print("✅ Manual recovery successful")
        print(f"📍 Stream active after recovery: {player.is_stream_active()}")
    else:
        print("❌ Manual recovery failed")
    
    # Cleanup
    print("\n🧹 Cleaning up...")
    player.cleanup()
    print("✅ Auto-recovery test complete!")

if __name__ == "__main__":
    test_auto_recovery()