#!/usr/bin/env python3
"""
Debug volume slider linking
"""

import pygame
pygame.init()
from src.dj_mixer import DJMixer

def main():
    dj = DJMixer()
    print('=== VOLUME SLIDER LINKING DEBUG ===')
    print(f'Waveform1 has volume_slider attr: {hasattr(dj.main_window.waveform1, "volume_slider")}')
    print(f'Waveform2 has volume_slider attr: {hasattr(dj.main_window.waveform2, "volume_slider")}')

    if hasattr(dj.main_window.waveform1, 'volume_slider'):
        print(f'Waveform1.volume_slider = {dj.main_window.waveform1.volume_slider}')
    if hasattr(dj.main_window.waveform2, 'volume_slider'):
        print(f'Waveform2.volume_slider = {dj.main_window.waveform2.volume_slider}')

    print(f'Volume slider 1 rect: {dj.main_window.volume_slider1.rect}')
    print(f'Volume slider 2 rect: {dj.main_window.volume_slider2.rect}')
    print(f'Waveform 1 rect: {dj.main_window.waveform1.rect}')
    print(f'Waveform 2 rect: {dj.main_window.waveform2.rect}')

if __name__ == "__main__":
    main()