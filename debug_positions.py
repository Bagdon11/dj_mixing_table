#!/usr/bin/env python3
"""
Debug component positions to check volume slider visibility and EQ panels
"""

import pygame
pygame.init()
from src.dj_mixer import DJMixer

def main():
    # Initialize without running the main loop
    import signal
    import sys
    
    def timeout_handler(signum, frame):
        print("Debug timeout - exiting...")
        sys.exit(0)
    
    # Set timeout for Windows compatibility
    try:
        dj = DJMixer()
        main_window = dj.main_window
    except Exception as e:
        print(f"Error initializing: {e}")
        return
    
    print('=== COMPONENT POSITION DEBUG ===')
    print(f'Window size: {main_window.width}x{main_window.height}')
    print()
    
    print('=== VOLUME SLIDERS ===')
    print(f'Volume Slider 1:')
    print(f'  - rect: {main_window.volume_slider1.rect}')
    print(f'  - track_rect: {main_window.volume_slider1.track_rect}')
    print(f'  - value: {main_window.volume_slider1.value}')
    print()
    
    print(f'Volume Slider 2:')
    print(f'  - rect: {main_window.volume_slider2.rect}')
    print(f'  - track_rect: {main_window.volume_slider2.track_rect}')
    print(f'  - value: {main_window.volume_slider2.value}')
    print()
    
    print('=== EQ PANELS ===')
    print(f'EQ Panel 1:')
    print(f'  - rect: {main_window.eq_panel1.rect}')
    print(f'  - knobs: {[knob.name for knob in main_window.eq_panel1.knobs]}')
    print(f'  - Bass knob center: {main_window.eq_panel1.knobs[2].center if len(main_window.eq_panel1.knobs) > 2 else "No bass knob"}')
    print()
    
    print(f'EQ Panel 2:')
    print(f'  - rect: {main_window.eq_panel2.rect}')
    print(f'  - knobs: {[knob.name for knob in main_window.eq_panel2.knobs]}')
    print(f'  - Bass knob center: {main_window.eq_panel2.knobs[2].center if len(main_window.eq_panel2.knobs) > 2 else "No bass knob"}')
    print()
    
    print('=== LAYOUT REGIONS ===')
    critical_regions = ['volume1', 'volume2', 'eq1', 'eq2', 'waveform1', 'waveform2']
    for name in critical_regions:
        if name in main_window.regions:
            rect = main_window.regions[name]
            print(f'{name}: x={rect.x}, y={rect.y}, w={rect.width}, h={rect.height}')
    
    print()
    print('=== VISIBILITY CHECK ===')
    # Check if volume sliders are off-screen or too small
    v1_rect = main_window.volume_slider1.rect
    v2_rect = main_window.volume_slider2.rect
    
    print(f'Volume 1 visibility:')
    print(f'  - On screen: {0 <= v1_rect.x < main_window.width and 0 <= v1_rect.y < main_window.height}')
    print(f'  - Size > 0: {v1_rect.width > 0 and v1_rect.height > 0}')
    
    print(f'Volume 2 visibility:')
    print(f'  - On screen: {0 <= v2_rect.x < main_window.width and 0 <= v2_rect.y < main_window.height}')
    print(f'  - Size > 0: {v2_rect.width > 0 and v2_rect.height > 0}')

if __name__ == "__main__":
    main()