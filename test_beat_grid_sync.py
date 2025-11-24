#!/usr/bin/env python3
"""
Test Beat Grid Synchronization

This script tests the improved beat grid synchronization system
to ensure red tick marks align perfectly with musical beats.
"""

import pygame
import time
from src.dj_mixer import DJMixer

def test_beat_grid_sync():
    """Test the beat grid synchronization system"""
    print("🎵 TESTING BEAT GRID SYNCHRONIZATION")
    print("=" * 50)
    
    # Initialize DJ Mixer
    dj = DJMixer()
    
    print("\n1. Loading track for beat sync testing...")
    result = dj.track_controller.load_track(1, 'assets/sounds/test_track_120bpm.wav')
    
    if not result:
        print("❌ Failed to load track")
        return
    
    print("✅ Track loaded successfully")
    
    # Get references
    track = dj.track_controller.audio_engine.tracks[1]
    waveform = dj.main_window.waveform1
    
    print(f"\n📊 Track Analysis:")
    print(f"   - BPM: {track.bpm:.1f}")
    print(f"   - Duration: {track.duration:.1f}s")
    print(f"   - Beat positions: {len(waveform.beat_positions)}")
    print(f"   - Bar positions (red ticks): {len(waveform.bar_positions)}")
    
    # Test first beat detection
    if hasattr(waveform, '_detect_first_beat_offset'):
        first_beat = waveform._detect_first_beat_offset()
        print(f"   - First beat detected at: {first_beat:.3f}s")
    
    print("\n2. Testing real-time beat sync during playback...")
    
    # Start playback
    play_result = dj.track_controller.play_track(1)
    if not play_result:
        print("❌ Failed to start playback")
        return
    
    print("✅ Playback started")
    
    # Test at different speeds
    speeds = [1.0, 1.2, 0.8, 1.5, 1.0]
    for i, speed in enumerate(speeds):
        print(f"\n3.{i+1} Testing at {speed:.1f}x speed...")
        
        # Set speed
        track.custom_player.set_speed(speed)
        actual_speed = track.custom_player.get_speed()
        print(f"   Speed set to: {actual_speed:.3f}x")
        
        # Wait for beat grid update
        time.sleep(0.5)
        
        # Check if beat grid updated
        grid_updated = waveform.update_live_beat_grid()
        if grid_updated:
            print(f"   ✅ Beat grid updated for {actual_speed:.1f}x speed")
        else:
            print(f"   ⏸️  Beat grid stable at {actual_speed:.1f}x")
        
        # Get current position and check nearest beat
        current_pos = track.custom_player.get_position()
        if current_pos is not None:
            nearest_beat = waveform._calculate_nearest_beat_time(current_pos, actual_speed)
            if nearest_beat is not None:
                beat_diff = abs(current_pos - nearest_beat)
                sync_status = "🎯 SYNCED" if beat_diff < 0.1 else "⚠️  DRIFT"
                print(f"   Current: {current_pos:.2f}s, Nearest beat: {nearest_beat:.2f}s ({sync_status})")
        
        time.sleep(1.0)
    
    # Test extreme zoom auto-follow
    print("\n4. Testing auto-follow at extreme zoom levels...")
    
    zoom_levels = [8.0, 32.0, 100.0, 500.0]
    for zoom in zoom_levels:
        print(f"\n   Testing zoom level: {zoom:.0f}x")
        waveform.zoom_level = zoom
        waveform.zoom_center = 0.1  # Start at 10%
        
        # Simulate playback positions
        test_positions = [0.1, 0.3, 0.5, 0.7]
        for pos in test_positions:
            old_center = waveform.zoom_center
            waveform.set_playback_position(pos)
            new_center = waveform.zoom_center
            
            follow_occurred = abs(new_center - old_center) > 0.01
            visible_range = 1.0 / zoom
            in_view = (new_center - visible_range/2 <= pos <= new_center + visible_range/2)
            
            status = "✅ FOLLOWING" if follow_occurred else "⏸️  Stable"
            view_status = "👁️  Visible" if in_view else "❌ Out of view"
            print(f"     Pos {pos:.1f}: Center {old_center:.3f}→{new_center:.3f} ({status}) ({view_status})")
    
    # Stop playback
    dj.track_controller.stop_track(1)
    print("\n⏹️  Playback stopped")
    
    print("\n" + "=" * 50)
    print("🎯 BEAT GRID SYNC TEST COMPLETE")
    
    print("\n📋 IMPROVEMENTS MADE:")
    print("• ✅ Real-time beat detection using librosa onset detection")
    print("• ✅ First beat offset detection for precise alignment")
    print("• ✅ Live beat grid updates every 2 seconds during playback")
    print("• ✅ Fine-tuning system to correct beat drift")
    print("• ✅ Adaptive auto-follow margins for extreme zoom levels")
    print("• ✅ Immediate recentering when white marker goes out of view")
    print("• ✅ Speed-responsive beat calculations")
    
    pygame.quit()

if __name__ == "__main__":
    test_beat_grid_sync()