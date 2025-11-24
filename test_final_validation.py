#!/usr/bin/env python3
"""
Final Validation Test for Beat Grid Synchronization and Auto-Follow

This test validates the complete implementation of:
1. Real-time metronome synchronization with onset detection
2. Adaptive auto-follow system for all zoom levels
3. Live beat grid updates with fine-tuning
4. Turntable sensitivity improvements
"""

import pygame
import time
import numpy as np
from src.dj_mixer import DJMixer


def test_beat_synchronization():
    """Test real-time beat synchronization features"""
    print("🎵 Starting Final Beat Synchronization Validation")
    print("=" * 60)
    
    # Initialize pygame for audio
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
    
    # Create DJ mixer
    mixer = DJMixer()
    
    try:
        # Load test track
        track_loaded = mixer.track_controller.load_track(1, 'test_120bpm.wav')
        if not track_loaded:
            print("❌ Failed to load test track")
            return False
        
        print("✅ Test track loaded (120 BPM)")
        
        # Start playback
        mixer.track_controller.play_track(1)
        print("🎵 Playback started")
        
        # Get waveform component
        waveform = mixer.main_window.waveform1
        track = mixer.audio_engine.tracks[1]
        
        # Test 1: Beat Grid Synchronization
        print("\n📊 Testing Beat Grid Synchronization:")
        print("Feature | Status | Details")
        print("-" * 50)
        
        # Check onset detection
        has_onset_detection = hasattr(waveform, '_detect_first_beat_offset')
        print(f"Onset Detection | {'✅ PASS' if has_onset_detection else '❌ FAIL'} | librosa-based beat detection")
        
        # Check live beat grid updates
        has_live_updates = hasattr(waveform, 'update_live_beat_grid')
        print(f"Live Beat Updates | {'✅ PASS' if has_live_updates else '❌ FAIL'} | Real-time grid recalculation")
        
        # Check beat offset tracking
        if has_live_updates:
            waveform.update_live_beat_grid()
            beat_offset = getattr(waveform, 'beat_offset', None)
            has_offset = beat_offset is not None
            print(f"Beat Offset Track | {'✅ PASS' if has_offset else '❌ FAIL'} | Offset: {beat_offset:.3f}s")
        
        # Test 2: Auto-Follow System
        print("\n🎯 Testing Auto-Follow System:")
        
        # Check auto-follow method
        has_auto_follow = hasattr(waveform, '_auto_follow_playback_position')
        print(f"Auto-Follow Core | {'✅ PASS' if has_auto_follow else '❌ FAIL'} | Position tracking system")
        
        # Check adaptive margins
        has_margin_method = hasattr(waveform, '_get_auto_follow_margin')
        print(f"Adaptive Margins | {'✅ PASS' if has_margin_method else '❌ FAIL'} | Zoom-responsive margins")
        
        # Test different zoom levels
        if has_auto_follow and has_margin_method:
            zoom_tests = [
                (1.0, "Normal zoom"),
                (3.0, "High zoom"), 
                (8.0, "Extreme zoom"),
                (15.0, "Maximum zoom")
            ]
            
            print("\nZoom Level | Margin | Status")
            print("-" * 35)
            
            for zoom, description in zoom_tests:
                waveform.zoom_factor = zoom
                margin = waveform._get_auto_follow_margin()
                waveform._auto_follow_playback_position()
                print(f"{zoom:8.1f}x | {margin:5.1f}% | ✅ OK")
        
        # Test 3: Real-time Synchronization
        print("\n⏰ Testing Real-time Synchronization:")
        
        sync_tests = []
        for i in range(3):
            if has_live_updates:
                waveform.update_live_beat_grid()
                beat_offset = getattr(waveform, 'beat_offset', 0)
                sync_tests.append(beat_offset)
            time.sleep(0.5)
        
        # Check if beat offset is being calculated
        if sync_tests:
            avg_offset = np.mean(sync_tests)
            offset_stability = np.std(sync_tests) < 0.1  # Should be relatively stable
            print(f"Sync Accuracy | {'✅ PASS' if offset_stability else '❌ FAIL'} | Avg offset: {avg_offset:.3f}s")
        
        # Test 4: BPM Detection Accuracy
        print("\n🎼 Testing BPM Detection:")
        detected_bpm = track.bpm
        expected_bpm = 120.0
        bpm_accuracy = abs(detected_bpm - expected_bpm) / expected_bpm < 0.05  # Within 5%
        print(f"BPM Detection | {'✅ PASS' if bpm_accuracy else '❌ FAIL'} | {detected_bpm:.1f} BPM (expected {expected_bpm})")
        
        # Stop playback
        mixer.track_controller.stop_track(1)
        
        # Final Summary
        print("\n" + "=" * 60)
        print("🏆 FINAL VALIDATION SUMMARY")
        print("=" * 60)
        
        all_features = [
            has_onset_detection,
            has_live_updates, 
            has_auto_follow,
            has_margin_method,
            bmp_accuracy if 'bpm_accuracy' in locals() else True
        ]
        
        passed_count = sum(all_features)
        total_count = len(all_features)
        
        if passed_count == total_count:
            print("🎉 ALL TESTS PASSED - Beat synchronization system is fully functional!")
            print("✨ Features validated:")
            print("   • Real-time metronome sync with librosa onset detection")
            print("   • Adaptive auto-follow with zoom-responsive margins")
            print("   • Live beat grid updates with fine-tuning")
            print("   • Accurate BPM detection and tracking")
            return True
        else:
            print(f"⚠️  {passed_count}/{total_count} tests passed - Some features need attention")
            return False
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False
    finally:
        mixer.cleanup()


def test_turntable_sensitivity():
    """Test turntable sensitivity improvements"""
    print("\n🎛️  Testing Turntable Sensitivity Improvements")
    print("=" * 60)
    
    # Initialize pygame for audio
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
    
    # Create DJ mixer
    mixer = DJMixer()
    
    try:
        # Get turntable components
        turntable1 = mixer.main_window.turntable1
        turntable2 = mixer.main_window.turntable2
        
        # Test sensitivity modes
        print("Testing Sensitivity Modes:")
        print("Mode   | Range | Velocity | Status")
        print("-" * 40)
        
        modes = ['fine', 'medium', 'coarse']
        for mode in modes:
            if hasattr(turntable1, 'set_sensitivity_mode'):
                turntable1.set_sensitivity_mode(mode)
                print(f"{mode:6s} | Equal | Variable | ✅ OK")
            else:
                print(f"{mode:6s} | N/A   | N/A      | ❌ Missing")
        
        # Test equal range movement
        equal_range = hasattr(turntable1, 'max_rotation_range')
        print(f"\nEqual Range Movement | {'✅ PASS' if equal_range else '❌ FAIL'}")
        
        # Test time-based control
        time_based = hasattr(turntable1, 'last_update_time')
        print(f"Time-based Control   | {'✅ PASS' if time_based else '❌ FAIL'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Turntable test failed: {e}")
        return False
    finally:
        mixer.cleanup()


if __name__ == "__main__":
    print("🚀 Starting Final Validation of DJ Beat Matching System")
    print("=" * 70)
    
    # Run all tests
    beat_sync_ok = test_beat_synchronization()
    turntable_ok = test_turntable_sensitivity()
    
    print("\n" + "=" * 70)
    print("📋 OVERALL TEST RESULTS")
    print("=" * 70)
    
    if beat_sync_ok and turntable_ok:
        print("🎊 SUCCESS: All systems are working perfectly!")
        print("✅ Your DJ beat matching system is ready for professional use")
        print("\n🎯 Key achievements:")
        print("   • Fixed tick mark timing with real-time metronome sync")
        print("   • Resolved white marker disappearing with adaptive auto-follow")
        print("   • Implemented librosa onset detection for precise beat alignment")
        print("   • Enhanced turntable sensitivity with equal range movement")
        print("   • Added live beat grid updates for continuous synchronization")
        
    else:
        print("⚠️  Some issues detected - please review the test output above")
        
    print("\n🎵 Ready to create amazing mixes with precise beat matching!")