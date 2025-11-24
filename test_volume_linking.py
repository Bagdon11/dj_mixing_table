#!/usr/bin/env python3
"""
Quick debug script to test volume slider linking
"""

import pygame
pygame.init()
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from dj_mixer import DJMixer
    
    dj = DJMixer()
    
    print('=== VOLUME SLIDER LINKING DEBUG ===')
    print(f'Waveform 1 has volume_slider attribute: {hasattr(dj.main_window.waveform1, "volume_slider")}')
    print(f'Waveform 2 has volume_slider attribute: {hasattr(dj.main_window.waveform2, "volume_slider")}')
    
    if hasattr(dj.main_window.waveform1, 'volume_slider'):
        print(f'Waveform 1 volume_slider is: {dj.main_window.waveform1.volume_slider}')
        print(f'Volume slider 1 is: {dj.main_window.volume_slider1}')
        print(f'They are the same object: {dj.main_window.waveform1.volume_slider is dj.main_window.volume_slider1}')
    
    print()
    print('=== INITIAL POSITIONS ===')
    print(f'Waveform 1 rect: {dj.main_window.waveform1.rect}')
    print(f'Volume slider 1 rect: {dj.main_window.volume_slider1.rect}')
    
    print()
    print('=== TESTING MANUAL UPDATE ===')
    # Manually test the update_layout method
    import pygame
    test_rect = pygame.Rect(100, 100, 800, 100)
    print(f'Testing waveform update with rect: {test_rect}')
    dj.main_window.waveform1.update_layout(test_rect)
    print(f'After update - Volume slider 1 rect: {dj.main_window.volume_slider1.rect}')
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    print("Exiting...")
    pygame.quit()