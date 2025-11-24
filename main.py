"""
DJ Mixing Table - Main Application Entry Point

A professional DJ mixing application with dual track support, 
automatic BPM matching, and comprehensive audio controls.
"""

import sys
import os
import pygame
from src.dj_mixer import DJMixer


def main():
    """Main application entry point"""
    try:
        # Initialize pygame
        pygame.init()
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=2048)
        pygame.mixer.init()
        
        # Create and run the DJ mixer application
        dj_mixer = DJMixer()
        dj_mixer.run()
        
    except KeyboardInterrupt:
        print("\nShutting down DJ Mixing Table...")
    except Exception as e:
        print(f"Error starting DJ Mixing Table: {e}")
        sys.exit(1)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()