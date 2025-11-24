#!/usr/bin/env python3
"""
Test Metronome Sync and Auto-Follow Features

This script demonstrates the new real-time metronome synchronization
and auto-follow playback position features.
"""

import pygame
import time
from src.dj_mixer import DJMixer

def test_metronome_sync_features():
    """Test the new metronome sync and auto-follow features"""
    print("🎛️ TESTING METRONOME SYNC & AUTO-FOLLOW")
    print("=" * 50)
    
    # Initialize DJ Mixer
    dj = DJMixer()
    
    print("\n1. Loading test track for metronome sync testing...")
    result = dj.track_controller.load_track(1, 'assets/sounds/test_track_120bpm.wav')
    
    if result:
        print("✅ Track loaded successfully")
        
        # Get track and waveform references
        track = dj.track_controller.audio_engine.tracks[1]
        waveform = dj.main_window.waveform1
        
        print(f"📊 Track Info:")
        print(f"   - BPM: {track.bpm:.1f}")
        print(f"   - Duration: {track.duration:.1f}s")
        print(f"   - Beat positions: {len(waveform.beat_positions)}")
        print(f"   - Bar positions: {len(waveform.bar_positions)}")
        
        print("\n2. Testing metronome sync connection...")
        if hasattr(waveform, 'connected_track') and waveform.connected_track:
            print("✅ Waveform connected to track for metronome sync")
            
            # Test real-time beat position calculation
            if track.custom_player:
                print("✅ Custom player available for real-time sync")
                
                # Start playback to test sync
                print("\n3. Starting playback to test metronome sync...")
                play_result = dj.track_controller.play_track(1)
                
                if play_result:
                    print("✅ Playback started")
                    
                    # Test auto-follow at different zoom levels
                    print("\n4. Testing auto-follow at different zoom levels...")
                    
                    for zoom_level in [2.0, 5.0, 10.0]:
                        print(f"   Setting zoom to {zoom_level}x...")
                        waveform.zoom_level = zoom_level
                        waveform.zoom_center = 0.1  # Start at 10%
                        
                        # Simulate playback progression
                        for pos in [0.1, 0.3, 0.5, 0.7]:
                            old_center = waveform.zoom_center
                            waveform.set_playback_position(pos)
                            new_center = waveform.zoom_center
                            
                            if abs(new_center - old_center) > 0.01:
                                print(f"   📍 Auto-follow: {old_center:.3f} → {new_center:.3f} (playback at {pos:.3f})")
                    
                    # Test live beat grid updates
                    print("\n5. Testing live beat grid updates...")
                    initial_speed = track.custom_player.get_speed()
                    print(f"   Initial speed: {initial_speed:.3f}x")
                    
                    # Change speed to test beat grid sync
                    for speed in [1.5, 0.8, 1.2]:
                        print(f"   Changing speed to {speed:.1f}x...")
                        track.custom_player.set_speed(speed)
                        
                        # Update beat grid
                        grid_updated = waveform.update_live_beat_grid()
                        if grid_updated:
                            print(f"   ✅ Beat grid updated for speed {speed:.1f}x")
                        
                        time.sleep(0.5)
                    
                    # Stop playback
                    dj.track_controller.stop_track(1)
                    print("⏹️  Playback stopped")
                    
                else:
                    print("❌ Failed to start playback")
            else:
                print("❌ No custom player available")
        else:
            print("❌ Waveform not connected for metronome sync")
    else:
        print("❌ Failed to load track")
    
    print("\n" + "=" * 50)
    print("🎯 METRONOME SYNC & AUTO-FOLLOW TEST COMPLETE")
    print("\nNew Features:")
    print("• Real-time metronome sync with playing music")
    print("• Accurate beat grid distances based on actual tempo")
    print("• Auto-follow white marker when zoomed in")
    print("• Dynamic beat grid updates during speed changes")
    print("• Smooth zoom centering for continuous tracking")
    
    pygame.quit()

if __name__ == "__main__":
    test_metronome_sync_features()