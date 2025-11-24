#!/usr/bin/env python3
"""
Debug tool to check DJ mixer state when issues occur
"""

import sys
import os

# Add src to path
sys.path.append('src')

def check_dj_state():
    """Check the current state of DJ mixer components"""
    try:
        import pygame
        pygame.init()
        
        from src.dj_mixer import DJMixer
        
        print("🔍 Creating DJ Mixer for state check...")
        dj = DJMixer()
        
        print("\n📊 DJ MIXER STATE CHECK")
        print("=" * 50)
        
        # Check audio engine state
        engine = dj.audio_engine
        print(f"🎵 Audio Engine: {type(engine).__name__}")
        print(f"   Sample Rate: {engine.sample_rate}")
        print(f"   Tracks Loaded: {len(engine.tracks)}")
        
        # Check each track
        for track_id, track in engine.tracks.items():
            print(f"\n🎶 Track {track_id}:")
            print(f"   Loaded: {track.is_loaded}")
            print(f"   Playing: {track.is_playing}")
            print(f"   Paused: {track.is_paused}")
            print(f"   Position: {track.position:.2f}s")
            print(f"   Duration: {track.duration:.2f}s")
            
            if hasattr(track, 'custom_player') and track.custom_player:
                player = track.custom_player
                print(f"   Custom Player: ✅ Available")
                print(f"   Stream Active: {player.is_stream_active()}")
                print(f"   Player Position: {player.get_position():.2f}s")
                print(f"   Player Playing: {player.is_playing}")
                print(f"   Player Paused: {player.is_paused}")
            else:
                print(f"   Custom Player: ❌ Not available")
                
            if track.sound:
                print(f"   Pygame Sound: ✅ Available")
            else:
                print(f"   Pygame Sound: ❌ Not available")
        
        # Check pygame mixer
        print(f"\n🎮 Pygame Mixer:")
        print(f"   Initialized: {pygame.mixer.get_init() is not None}")
        if pygame.mixer.get_init():
            print(f"   Settings: {pygame.mixer.get_init()}")
        
        print("\n✅ State check complete!")
        
    except Exception as e:
        print(f"❌ Error during state check: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_dj_state()