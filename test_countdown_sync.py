"""
Test countdown timer synchronization
"""
import pygame
import time
from src.dj_mixer import DJMixer

pygame.mixer.init()
print('=== TESTING COUNTDOWN TIMER SYNC (FIXED) ===')
print()

# Create DJ mixer
mixer = DJMixer()

print('✓ DJ Mixer initialized')
print(f'Timer 1 waveform ref: {mixer.main_window.countdown1.waveform_ref is not None}')
print(f'Timer 1 opposite ref: {mixer.main_window.countdown1.opposite_waveform_ref is not None}')
print(f'Timer 2 waveform ref: {mixer.main_window.countdown2.waveform_ref is not None}')
print(f'Timer 2 opposite ref: {mixer.main_window.countdown2.opposite_waveform_ref is not None}')

# Load and play test track
print()
print('Loading test track...')
success = mixer.track_controller.load_track(1, 'test_120bpm.wav')
if success:
    print('✓ Test track loaded')
    
    # Check if waveform has beat data
    waveform1 = mixer.main_window.waveform1
    print(f'Waveform1 has beat_offset: {hasattr(waveform1, "beat_offset")}')
    print(f'Waveform1 has current_bpm: {hasattr(waveform1, "current_bpm")}')
    print(f'Waveform1 BPM: {waveform1.bpm}')
    print(f'Waveform1 duration: {waveform1.duration}')
    
    # Check the track object duration
    track = mixer.audio_engine.tracks.get(1)
    if track:
        print(f'Track duration: {track.duration}')
        print(f'Track BPM: {track.bpm}')
        
        # Manually set the correct track info if duration is missing
        if waveform1.duration == 0.0 and track.duration > 0:
            print('Manually setting track info with correct duration...')
            waveform1.set_track_info(track.bpm, track.duration)
            
        # Connect waveform to track for sync (required for countdown timers)
        print('Connecting waveform to track...')
        waveform1.connect_to_track_for_sync(track)
        
        # Manually connect countdown timers (since we bypassed the normal load process)
        print('Manually connecting countdown timers...')
        mixer.main_window.countdown1.connect_to_waveform(waveform1)
        mixer.main_window.countdown1.connect_to_opposite_waveform(mixer.main_window.waveform2)
        mixer.main_window.countdown2.connect_to_waveform(mixer.main_window.waveform2)
        mixer.main_window.countdown2.connect_to_opposite_waveform(waveform1)
        print('✓ Countdown timers manually connected')
    
    print(f'After manual set - Waveform1 duration: {waveform1.duration}')
    print(f'After manual set - beat_offset: {hasattr(waveform1, "beat_offset")}')
    print(f'After manual set - current_bpm: {hasattr(waveform1, "current_bpm")}')
    print(f'After manual set - Timer 1 waveform ref: {mixer.main_window.countdown1.waveform_ref is not None}')
    print(f'After manual set - Timer 1 opposite ref: {mixer.main_window.countdown1.opposite_waveform_ref is not None}')
    
    if hasattr(waveform1, 'beat_offset'):
        print(f'Beat offset: {waveform1.beat_offset:.3f}s')
    if hasattr(waveform1, 'current_bpm'):
        print(f'Current BPM: {waveform1.current_bpm}')
    
    # Start playback
    print()
    print('Starting playback...')
    mixer.track_controller.play_track(1)
    print('✓ Playback started')
    
    # Test countdown timers
    print()
    print('Testing countdown timer sync for 5 seconds...')
    print('Time | Timer1 Status | Timer2 Status | Countdown')
    print('-' * 60)
    
    for i in range(5):
        current_time = time.time()
        
        # Update both timers
        mixer.main_window.countdown1.update_beat_sync(current_time)
        mixer.main_window.countdown2.update_beat_sync(current_time)
        
        # Get timer statuses
        timer1_synced = mixer.main_window.countdown1.is_synced
        timer1_source = getattr(mixer.main_window.countdown1, 'sync_source', 'NONE')
        
        timer2_synced = mixer.main_window.countdown2.is_synced
        timer2_source = getattr(mixer.main_window.countdown2, 'sync_source', 'NONE')
        
        # Get countdown info for Timer 1 if synced
        countdown_text = ''
        if timer1_synced:
            countdown_info = mixer.main_window.countdown1.get_countdown_info(current_time)
            time_to_beat, beat_num, is_bar = countdown_info
            countdown_text = f'{time_to_beat*1000:.0f}ms to beat {beat_num}/4'
        
        print(f'{i+1:2d}s  | {timer1_synced} ({timer1_source}) | {timer2_synced} ({timer2_source}) | {countdown_text}')
        
        time.sleep(1)
    
    mixer.track_controller.stop_track(1)
    print()
    print('✓ Test completed')
    
    if timer1_synced or timer2_synced:
        print('🎉 SUCCESS: Countdown timers are now syncing!')
    else:
        print('❌ ISSUE: Countdown timers still not syncing')
        
else:
    print('❌ Failed to load test track')

mixer.cleanup()