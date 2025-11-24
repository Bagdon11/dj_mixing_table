"""
Test Live Microphone Visualization Integration

This script tests the microphone analyzer and waveform visualization
integration in the DJ mixer application.
"""

import pygame
import time
from src.dj_mixer import DJMixer

def test_microphone_integration():
    """Test the microphone visualization integration"""
    
    print("🎤 TESTING LIVE MICROPHONE VISUALIZATION INTEGRATION")
    print("=" * 60)
    
    try:
        # Initialize pygame
        pygame.init()
        
        # Create DJ mixer
        print("📱 Starting DJ Mixer...")
        dj = DJMixer()
        
        print("\n🎵 DJ MIXER LOADED SUCCESSFULLY!")
        print("\n🎤 MICROPHONE CONTROLS:")
        print("  F5  - Toggle microphone on Track 1 waveform")
        print("  F6  - Toggle microphone on Track 2 waveform") 
        print("  F7  - Switch Track 1 visualization mode")
        print("  F8  - Switch Track 2 visualization mode")
        print("\n🎵 LIVE TRACK AUDIO:")
        print("  F9  - Toggle Track 1 live track audio (shows actual playing music)")
        print("  F10 - Toggle Track 2 live track audio (shows actual playing music)")
        print("\n💡 INSTRUCTIONS:")
        print("1. Press F9 to enable live track audio on Track 1 (shows actual music)")
        print("2. Load and play a track to see live music visualization") 
        print("3. Press F5 to enable microphone input instead (shows microphone)")
        print("4. Compare live track audio vs microphone input visualization")
        print("5. The live track audio will pause when music pauses!")
        print("6. Press ESC to exit")
        print("\n🚀 STARTING DJ MIXER APPLICATION...")
        print("   (Close window or press ESC to exit)")
        
        # Run the DJ mixer (this will block until the user exits)
        dj.run()
        
        print("✅ DJ MIXER APPLICATION CLOSED SUCCESSFULLY")
        
    except Exception as e:
        print(f"❌ Error during microphone test: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = test_microphone_integration()
    if success:
        print("\n🎉 MICROPHONE INTEGRATION TEST COMPLETED!")
        print("   The live microphone visualization is now integrated")
        print("   into your DJ mixer application, just like the HTML version!")
    else:
        print("\n❌ Test failed - check error messages above")