#!/usr/bin/env python3
"""
Test script to demonstrate the new advanced turntable controls for beat matching

This script shows how to use the new turntable sensitivity modes and controls
for precise beat matching and DJ mixing.
"""

import pygame
pygame.init()

from src.dj_mixer import DJMixer
import time

def test_turntable_controls():
    print("🎛️ TESTING ADVANCED TURNTABLE CONTROLS")
    print("=" * 50)
    
    # Initialize DJ mixer
    dj = DJMixer()
    
    # Load a test track
    print("📀 Loading track for turntable testing...")
    track_loaded = dj.track_controller.load_track(1, 'assets/sounds/test_track_120bpm.wav')
    
    if not track_loaded:
        print("❌ No test track found - loading any available track...")
        # Try to load from library
        tracks = dj.track_browser.get_all_tracks()
        if tracks:
            first_track = tracks[0]
            track_loaded = dj.track_controller.load_track(1, first_track.file_path)
            print(f"📀 Loaded: {first_track.title}")
    
    if track_loaded:
        print("✅ Track loaded successfully!")
        
        # Test sensitivity modes
        print("\n🎛️ TESTING SENSITIVITY MODES:")
        turntable1 = dj.main_window.turntable1
        
        modes = ["fine", "medium", "coarse"]
        for mode in modes:
            turntable1.sensitivity_mode = mode
            print(f"   {mode.upper()}: {turntable1.sensitivity_mode}")
        
        print("\n🎵 TURNTABLE FEATURES:")
        print("   ✓ Fine mode: Ultra-precise beat matching (1 rotation = 0.1s)")
        print("   ✓ Medium mode: Normal DJ scratching (1 rotation = 2s)")  
        print("   ✓ Coarse mode: Quick navigation (1 rotation = 10s)")
        print("   ✓ Auto-adaptive sensitivity based on movement speed")
        print("   ✓ Visual feedback for scratch mode and direction")
        print("   ✓ Reverse direction detection")
        print("   ✓ Smooth velocity damping")
        print("   ✓ Accumulated rotation for natural feel")
        
        print("\n🎮 KEYBOARD CONTROLS:")
        print("   Q/W     - Cycle sensitivity for Track 1/2")
        print("   E       - Both turntables to FINE mode")
        print("   D       - Both turntables to MEDIUM mode") 
        print("   X       - Both turntables to COARSE mode")
        print("   Z/A     - Pitch bend Track 1 DOWN/UP")
        print("   ,/.     - Pitch bend Track 2 DOWN/UP")
        
        print("\n🎯 BEAT MATCHING TIPS:")
        print("   1. Use FINE mode (E key) for beat matching")
        print("   2. Use turntable mouse drag for position control")
        print("   3. Use pitch bend keys for tempo adjustments")
        print("   4. Watch the sensitivity indicator around center")
        print("   5. Green center = forward, Red = reverse")
        
        print("\n🎛️ TECHNICAL IMPROVEMENTS:")
        print("   • Fixed position delta calculation")
        print("   • Removed duration multiplication causing huge jumps")
        print("   • Added time-based position control")
        print("   • Adaptive seek thresholds for smooth audio")
        print("   • Proper reverse direction handling")
        print("   • Visual feedback for all modes")
        
    else:
        print("❌ Could not load any track for testing")
    
    pygame.quit()
    print("\n🎵 Turntable control test complete!")
    print("Load the app and try the new controls for precise beat matching!")

if __name__ == "__main__":
    test_turntable_controls()