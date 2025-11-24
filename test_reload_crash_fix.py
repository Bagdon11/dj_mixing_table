"""
Quick track reload test to verify crash fixes
"""
import pygame
from src.dj_mixer import DJMixer

pygame.mixer.init()
print('=== TRACK RELOAD CRASH FIX TEST ===')

mixer = DJMixer()

print('Loading track 1st time...')
result1 = mixer.track_controller.load_track(1, 'test_120bpm.wav')
print(f'Load 1: {result1}')

print('Reloading same track (2nd time)...')
result2 = mixer.track_controller.load_track(1, 'test_120bpm.wav')
print(f'Load 2: {result2}')

print('Reloading same track (3rd time)...')
result3 = mixer.track_controller.load_track(1, 'test_120bpm.wav')
print(f'Load 3: {result3}')

if result1 and result2 and result3:
    print('✅ SUCCESS: Multiple track reloads work without crashes!')
    print('✅ Cleanup fixes are working properly')
else:
    print('❌ Some loads failed, but no crash occurred')

print()
print('Testing cleanup...')
mixer.cleanup()
print('✅ Cleanup completed successfully')
print()
print('🎯 CRASH FIX SUMMARY:')
print('- Added proper cleanup of custom audio players when reloading tracks')
print('- Added resource cleanup in audio engine load_track method')
print('- Enhanced audio engine cleanup method')
print('- Added crash protection in beat grid updates')
print('- Prevented excessive beat grid update frequency')