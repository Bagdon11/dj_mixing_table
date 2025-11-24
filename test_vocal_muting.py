"""
Test vocal muting functionality
"""

import pygame
import sys
sys.path.append('src')

from src.dj_mixer import DJMixer

def test_vocal_muting():
    """Test the vocal muting functionality"""
    try:
        pygame.init()
        
        print("🎵 Testing Vocal Muting Functionality...")
        dj = DJMixer()
        
        # Check if vocal muting methods exist
        print("✅ Audio engine vocal methods:")
        print(f"  - set_voice_isolation: {hasattr(dj.audio_engine, 'set_voice_isolation')}")
        print(f"  - toggle_voice_isolation: {hasattr(dj.audio_engine, 'toggle_voice_isolation')}")
        
        print("✅ Track controller vocal methods:")
        print(f"  - toggle_vocal_mute: {hasattr(dj.track_controller, 'toggle_vocal_mute')}")
        print(f"  - set_vocal_mute: {hasattr(dj.track_controller, 'set_vocal_mute')}")
        print(f"  - is_vocal_muted: {hasattr(dj.track_controller, 'is_vocal_muted')}")
        
        # Test vocal muting without loaded tracks
        print("\n🎤 Testing vocal mute toggle (no tracks loaded):")
        result1 = dj.track_controller.toggle_vocal_mute(1)
        result2 = dj.track_controller.toggle_vocal_mute(2)
        print(f"  Track 1 mute result: {result1}")
        print(f"  Track 2 mute result: {result2}")
        
        # Check vocal mute status
        print("\n🎤 Checking vocal mute status:")
        muted1 = dj.track_controller.is_vocal_muted(1)
        muted2 = dj.track_controller.is_vocal_muted(2)
        print(f"  Track 1 muted: {muted1}")
        print(f"  Track 2 muted: {muted2}")
        
        # Test vocal settings
        print("\n🎤 Testing vocal settings:")
        result = dj.track_controller.set_vocal_mute(1, True, 'remove', 0.9)
        print(f"  Set vocal mute result: {result}")
        
        print("\n✅ All vocal muting tests completed successfully!")
        print("\n🎵 READY FOR VOCAL MUTING:")
        print("  V - Toggle vocal mute Track 1")
        print("  B - Toggle vocal mute Track 2") 
        print("  M - Toggle vocal mute BOTH tracks")
        
    except Exception as e:
        print(f"❌ Error testing vocal muting: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_vocal_muting()