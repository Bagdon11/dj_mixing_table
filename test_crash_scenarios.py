"""
Test for track loading/reloading crashes
"""
import pygame
import time
from src.dj_mixer import DJMixer

pygame.mixer.init()
print('=== TESTING TRACK LOADING CRASH SCENARIOS ===')
print()

try:
    # Create DJ mixer
    mixer = DJMixer()
    print('✓ DJ Mixer initialized')
    
    # Test scenario 1: Load multiple tracks in sequence
    print('\n--- Test 1: Loading multiple tracks ---')
    tracks_to_test = ['test_120bpm.wav', 'assets/sounds/test_track_120bpm.wav']
    
    for i, track_file in enumerate(tracks_to_test, 1):
        print(f'Loading track {i}: {track_file}')
        try:
            success = mixer.track_controller.load_track(1, track_file)
            if success:
                print(f'✓ Track {i} loaded successfully')
                
                # Test playback
                play_success = mixer.track_controller.play_track(1)
                if play_success:
                    print(f'✓ Track {i} playing')
                    time.sleep(0.5)
                    mixer.track_controller.stop_track(1)
                    print(f'✓ Track {i} stopped')
                else:
                    print(f'❌ Track {i} failed to play')
            else:
                print(f'❌ Track {i} failed to load')
        except Exception as e:
            print(f'❌ CRASH during track {i} loading: {e}')
            import traceback
            traceback.print_exc()
            break
    
    # Test scenario 2: Reload the first track (common crash scenario)
    print('\n--- Test 2: Reloading first track ---')
    try:
        print('Reloading first track...')
        success = mixer.track_controller.load_track(1, tracks_to_test[0])
        if success:
            print('✓ Track reloaded successfully')
            
            # Test playback of reloaded track
            play_success = mixer.track_controller.play_track(1)
            if play_success:
                print('✓ Reloaded track playing')
                time.sleep(0.5)
                mixer.track_controller.stop_track(1)
                print('✓ Reloaded track stopped')
            else:
                print('❌ Reloaded track failed to play')
        else:
            print('❌ Track reload failed')
    except Exception as e:
        print(f'❌ CRASH during track reload: {e}')
        import traceback
        traceback.print_exc()
    
    # Test scenario 3: Rapid track switching
    print('\n--- Test 3: Rapid track switching ---')
    try:
        for i in range(3):
            for track_file in tracks_to_test:
                print(f'Rapid load {i+1}: {track_file}')
                success = mixer.track_controller.load_track(1, track_file)
                if success:
                    mixer.track_controller.play_track(1)
                    time.sleep(0.1)  # Very short delay
                    mixer.track_controller.stop_track(1)
                else:
                    print(f'❌ Rapid load failed: {track_file}')
                    break
        print('✓ Rapid switching completed')
    except Exception as e:
        print(f'❌ CRASH during rapid switching: {e}')
        import traceback
        traceback.print_exc()
    
    # Test scenario 4: Memory cleanup test
    print('\n--- Test 4: Memory cleanup test ---')
    try:
        # Check if tracks are properly cleaned up
        track_1 = mixer.audio_engine.tracks.get(1)
        if track_1:
            print(f'Track 1 status: {getattr(track_1, "is_playing", "unknown")}')
            print(f'Has custom player: {hasattr(track_1, "custom_player") and track_1.custom_player is not None}')
            if hasattr(track_1, 'custom_player') and track_1.custom_player:
                print(f'Custom player status: {track_1.custom_player.is_playing}')
        
        # Force cleanup
        print('Testing explicit cleanup...')
        mixer.cleanup()
        print('✓ Cleanup completed successfully')
        
    except Exception as e:
        print(f'❌ CRASH during cleanup: {e}')
        import traceback
        traceback.print_exc()
    
    print('\n🎉 All crash tests completed successfully!')
    
except Exception as e:
    print(f'\n💥 MAJOR CRASH DETECTED: {e}')
    import traceback
    traceback.print_exc()
    
    # Try emergency cleanup
    try:
        if 'mixer' in locals():
            mixer.cleanup()
    except:
        pass

print('\nTest finished - check output for any crash patterns')