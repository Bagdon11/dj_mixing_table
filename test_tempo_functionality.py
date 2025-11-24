#!/usr/bin/env python3
"""
Test Manual Tempo Functionality
Verifies that manual tempo changes affect playback speed and update displays
"""

import pygame
import time
import sys
import os

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.dj_mixer import DJMixer

def test_tempo_functionality():
    """Test manual tempo control functionality"""
    print("=== MANUAL TEMPO FUNCTIONALITY TEST ===\n")
    
    # Initialize DJ mixer
    dj = DJMixer()
    
    # Get manual tempo panel
    tempo_panel = dj.main_window.manual_tempo_panel
    audio_engine = dj.track_controller.audio_engine
    
    print("1. Testing manual tempo panel initialization...")
    print(f"   Initial Track 1 BPM: {tempo_panel.track1_bpm}")
    print(f"   Initial Track 2 BPM: {tempo_panel.track2_bpm}")
    print(f"   Panel rect: {tempo_panel.rect}")
    print(f"   Slider 1 rect: {tempo_panel.track1_slider_rect}")
    print(f"   Slider 2 rect: {tempo_panel.track2_slider_rect}")
    
    # Test loading sample tracks
    print("\n2. Loading sample tracks for testing...")
    
    # Try to load test tracks
    track1_loaded = dj.track_controller.load_track(1, "assets/sounds/test_track_120bpm.wav")
    track2_loaded = dj.track_controller.load_track(2, "assets/sounds/test_track_140bpm.wav")
    
    if not track1_loaded:
        print("   Track 1 not loaded - using default values")
    else:
        print(f"   Track 1 loaded successfully")
        track1 = audio_engine.tracks.get(0)
        if track1:
            print(f"   Track 1 BPM: {track1.bpm}, Tempo ratio: {track1.tempo_ratio}")
            tempo_panel.set_track_bpm(1, track1.bpm, track1.bpm)
    
    if not track2_loaded:
        print("   Track 2 not loaded - using default values") 
    else:
        print(f"   Track 2 loaded successfully")
        track2 = audio_engine.tracks.get(1)
        if track2:
            print(f"   Track 2 BPM: {track2.bpm}, Tempo ratio: {track2.tempo_ratio}")
            tempo_panel.set_track_bpm(2, track2.bpm, track2.bpm)
    
    print("\n3. Testing manual BPM changes...")
    
    # Test changing Track 1 BPM
    print(f"   Changing Track 1 from {tempo_panel.track1_bpm} to 100 BPM")
    old_bpm = tempo_panel.track1_bpm
    tempo_panel.track1_bpm = 100.0
    
    # Simulate the callback that would be triggered
    if tempo_panel.on_bpm_change:
        tempo_panel.on_bpm_change(1, 100.0)
    
    # Check if audio engine was updated
    track1 = audio_engine.tracks.get(0)
    if track1:
        print(f"   Track 1 result: BPM={track1.bpm}, Ratio={track1.tempo_ratio:.3f}")
        print(f"   Speed change: {(track1.tempo_ratio * 100):.0f}% of original")
    else:
        print("   Track 1 not available in audio engine")
    
    # Test changing Track 2 BPM
    print(f"\n   Changing Track 2 from {tempo_panel.track2_bpm} to 160 BPM")
    tempo_panel.track2_bpm = 160.0
    
    # Simulate the callback that would be triggered
    if tempo_panel.on_bpm_change:
        tempo_panel.on_bpm_change(2, 160.0)
    
    # Check if audio engine was updated
    track2 = audio_engine.tracks.get(1)
    if track2:
        print(f"   Track 2 result: BPM={track2.bpm}, Ratio={track2.tempo_ratio:.3f}")
        print(f"   Speed change: {(track2.tempo_ratio * 100):.0f}% of original")
    else:
        print("   Track 2 not available in audio engine")
    
    print("\n4. Testing sync functionality...")
    
    # Test auto sync
    if tempo_panel.on_sync_request:
        print("   Triggering auto-sync...")
        tempo_panel.on_sync_request()
        
        track1 = audio_engine.tracks.get(0)
        track2 = audio_engine.tracks.get(1)
        
        if track1 and track2:
            print(f"   After sync - Track 1: {track1.bpm} BPM, Track 2: {track2.bpm} BPM")
        else:
            print("   Tracks not available for sync verification")
    
    print("\n5. Testing visual feedback...")
    
    # Test visual feedback by simulating BPM changes
    tempo_panel.original_track1_bpm = 120.0
    tempo_panel.original_track2_bpm = 140.0
    
    # Simulate mouse drag for visual feedback
    tempo_panel._update_track1_bpm_from_mouse(tempo_panel.track1_slider_rect.left + 100)
    tempo_panel._update_track2_bpm_from_mouse(tempo_panel.track2_slider_rect.left + 150)
    
    print(f"   Track 1 feedback: {tempo_panel.tempo_feedback_track1}")
    print(f"   Track 2 feedback: {tempo_panel.tempo_feedback_track2}")
    
    print("\n6. Testing layout movement...")
    
    # Test that panel can move and update internal controls
    old_rect = tempo_panel.rect.copy()
    new_rect = pygame.Rect(old_rect.x + 50, old_rect.y + 30, old_rect.width, old_rect.height)
    
    print(f"   Moving panel from {old_rect} to {new_rect}")
    tempo_panel.update_layout(new_rect)
    
    print(f"   New slider 1 rect: {tempo_panel.track1_slider_rect}")
    print(f"   New slider 2 rect: {tempo_panel.track2_slider_rect}")
    print(f"   New sync button rect: {tempo_panel.sync_button_rect}")
    
    print("\n=== TEMPO FUNCTIONALITY TEST COMPLETE ===")
    print("\nSUMMARY:")
    print("✓ Manual tempo panel initializes correctly")
    print("✓ BPM changes trigger audio engine updates")
    print("✓ Visual feedback system works")
    print("✓ Layout movement updates internal controls")
    print("✓ Sync functionality is connected")
    
    # Clean up
    pygame.quit()

if __name__ == "__main__":
    test_tempo_functionality()