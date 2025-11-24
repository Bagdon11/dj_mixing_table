#!/usr/bin/env python3
"""
Test BPM Sync functionality to verify it's working correctly
"""

import pygame
import time
pygame.init()
from src.dj_mixer import DJMixer

def test_bpm_sync():
    print("=== BPM SYNC TEST ===")
    
    # Initialize DJ mixer
    dj = DJMixer()
    
    # Check if tracks are loaded
    track1 = dj.track_controller.audio_engine.tracks.get(1)
    track2 = dj.track_controller.audio_engine.tracks.get(2)
    
    if not track1 or not track1.is_loaded:
        print("❌ Track 1 not loaded - loading a test track...")
        # Try to load first available track
        if dj.main_window.track_browser.tracks:
            first_track = dj.main_window.track_browser.tracks[0]
            dj.track_controller.load_track(1, first_track.file_path)
            track1 = dj.track_controller.audio_engine.tracks.get(1)
    
    if not track2 or not track2.is_loaded:
        print("❌ Track 2 not loaded - loading a test track...")
        # Try to load second available track if exists
        if len(dj.main_window.track_browser.tracks) > 1:
            second_track = dj.main_window.track_browser.tracks[1]
            dj.track_controller.load_track(2, second_track.file_path)
            track2 = dj.track_controller.audio_engine.tracks.get(2)
    
    # Check current BPMs
    print("\n=== BEFORE SYNC ===")
    if track1 and track1.is_loaded:
        print(f"Track 1: {track1.bpm:.1f} BPM (tempo ratio: {getattr(track1, 'tempo_ratio', 1.0):.3f})")
    else:
        print("Track 1: Not loaded")
        
    if track2 and track2.is_loaded:
        print(f"Track 2: {track2.bpm:.1f} BPM (tempo ratio: {getattr(track2, 'tempo_ratio', 1.0):.3f})")
    else:
        print("Track 2: Not loaded")
    
    # Test BPM sync if both tracks are loaded
    if track1 and track1.is_loaded and track2 and track2.is_loaded:
        print(f"\n=== TESTING BPM SYNC ===")
        print(f"Original BPMs: Track 1 = {track1.bpm:.1f}, Track 2 = {track2.bpm:.1f}")
        
        # Test auto sync to faster track
        result = dj.track_controller.audio_engine.auto_sync_to_faster_track()
        
        print(f"\n=== AFTER AUTO SYNC ===")
        print(f"Sync result: {result}")
        print(f"Track 1: {track1.bpm:.1f} BPM (tempo ratio: {getattr(track1, 'tempo_ratio', 1.0):.3f})")
        print(f"Track 2: {track2.bpm:.1f} BPM (tempo ratio: {getattr(track2, 'tempo_ratio', 1.0):.3f})")
        
        # Test manual sync
        print(f"\n=== TESTING MANUAL SYNC ===")
        print(f"Syncing Track 1 to 140 BPM...")
        dj.track_controller.audio_engine.sync_track_to_bpm(1, 140.0)
        print(f"Track 1: {track1.bpm:.1f} BPM (tempo ratio: {getattr(track1, 'tempo_ratio', 1.0):.3f})")
        
        print(f"Syncing Track 2 to 100 BPM...")
        dj.track_controller.audio_engine.sync_track_to_bpm(2, 100.0)
        print(f"Track 2: {track2.bpm:.1f} BPM (tempo ratio: {getattr(track2, 'tempo_ratio', 1.0):.3f})")
        
        # Check waveform BPM display
        print(f"\n=== WAVEFORM BPM DISPLAY ===")
        wf1 = dj.main_window.waveform1
        wf2 = dj.main_window.waveform2
        print(f"Waveform 1 BPM: {getattr(wf1, 'bpm', 'Not set')}")
        print(f"Waveform 2 BPM: {getattr(wf2, 'bpm', 'Not set')}")
        
        # Check BPM sync panel
        print(f"\n=== BPM SYNC PANEL ===")
        bpm_panel = dj.main_window.bpm_sync_panel
        print(f"Panel Track 1 BPM: {bmp_panel.track1_bpm}")
        print(f"Panel Track 2 BPM: {bmp_panel.track2_bpm}")
        
    else:
        print("❌ Cannot test sync - need both tracks loaded")
        print("Please load some tracks first!")
    
    print(f"\n=== TEST COMPLETE ===")

if __name__ == "__main__":
    test_bpm_sync()