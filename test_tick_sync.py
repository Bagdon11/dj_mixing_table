"""
Test to verify red tick marks and countdown timer synchronization
"""
import pygame
import time
import math
from src.dj_mixer import DJMixer

pygame.mixer.init()
print('=== TESTING RED TICK MARKS & COUNTDOWN TIMER SYNC ===')
print()

# Create DJ mixer
mixer = DJMixer()

# Load and play test track
success = mixer.track_controller.load_track(1, 'test_120bpm.wav')
if success:
    print('✓ Test track loaded')
    
    # Connect everything manually for test
    waveform1 = mixer.main_window.waveform1
    track = mixer.audio_engine.tracks.get(1)
    
    if track and waveform1.duration == 0.0:
        waveform1.set_track_info(track.bpm, track.duration)
        waveform1.connect_to_track_for_sync(track)
        mixer.main_window.countdown1.connect_to_waveform(waveform1)
        mixer.main_window.countdown1.connect_to_opposite_waveform(mixer.main_window.waveform2)
        
    # Start playback
    mixer.track_controller.play_track(1)
    print('✓ Playback started')
    
    print()
    print('Synchronization Test Results:')
    print('Track Pos | Waveform Beat | Countdown Beat | Red Tick Due | Sync Status')
    print('-' * 80)
    
    for i in range(10):
        current_time = time.time()
        
        # Get track position
        track_pos = track.position
        
        # Update countdown timer
        mixer.main_window.countdown1.update_beat_sync(current_time)
        
        # Get countdown info
        if mixer.main_window.countdown1.is_synced:
            countdown_info = mixer.main_window.countdown1.get_countdown_info(current_time)
            time_to_beat, beat_num, is_bar = countdown_info
            countdown_status = f'{time_to_beat*1000:.0f}ms to {beat_num}/4'
        else:
            countdown_status = 'NOT SYNCED'
        
        # Calculate waveform beat timing
        if hasattr(waveform1, 'beat_offset') and hasattr(waveform1, 'current_bpm'):
            beat_interval = 60.0 / waveform1.current_bpm
            waveform_beat_time = (track_pos - waveform1.beat_offset) % beat_interval
            waveform_time_to_beat = beat_interval - waveform_beat_time
            waveform_beat_num = int((track_pos - waveform1.beat_offset) / beat_interval) % 4 + 1
            
            # Check if red tick mark should appear soon (bar beat = beat 1)
            total_beats = int((track_pos - waveform1.beat_offset) / beat_interval)
            is_bar_beat_coming = ((total_beats + 1) % 4) == 0
            red_tick_status = 'YES' if is_bar_beat_coming else 'no'
            
            waveform_status = f'{waveform_time_to_beat*1000:.0f}ms to {waveform_beat_num}/4'
            
            # Compare timing accuracy
            timing_diff = abs(waveform_time_to_beat - time_to_beat)
            sync_status = '✓ GOOD' if timing_diff < 0.05 else f'✗ OFF by {timing_diff*1000:.0f}ms'
            
        else:
            waveform_status = 'NO BEAT DATA'
            red_tick_status = 'no'
            sync_status = '✗ NO DATA'
        
        print(f'{track_pos:7.2f}s | {waveform_status:13s} | {countdown_status:14s} | {red_tick_status:8s} | {sync_status}')
        
        time.sleep(0.5)
    
    mixer.track_controller.stop_track(1)
    print()
    print('✓ Synchronization test completed')
    
    print()
    print(' SUMMARY:')
    print('- Red tick marks appear every 4th beat (bar beats)')
    print('- Countdown timers now use track position instead of system time')
    print('- Both should be perfectly synchronized to the same beat grid')
    print('- Look for "✓ GOOD" sync status for proper synchronization')
    
else:
    print('❌ Failed to load test track')

mixer.cleanup()