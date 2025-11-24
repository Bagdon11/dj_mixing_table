"""
DJ Mixer - Main Application Class

This module contains the main DJMixer class that orchestrates the entire
DJ mixing table application, including GUI setup, audio management,
and user interactions.
"""

import pygame
import sys
import os
from typing import Optional, List, Dict, Any

from .audio_engine import AudioEngine
from .gui.main_window import MainWindow
from .controllers.track_controller import TrackController
from .utils.config_manager import ConfigManager


class DJMixer:
    """Main DJ Mixer application class"""
    
    def __init__(self):
        """Initialize the DJ Mixer application"""
        self.running = False
        self.clock = pygame.time.Clock()
        self.config_manager = ConfigManager()
        
        # Initialize core components
        self.audio_engine = AudioEngine()
        self.track_controller = TrackController(self.audio_engine)
        self.main_window = MainWindow(
            track_controller=self.track_controller,
            config_manager=self.config_manager
        )
        
        print("DJ Mixing Table initialized successfully!")
    
    def run(self):
        """Main application loop"""
        self.running = True
        
        try:
            print("Starting main application loop...")
            while self.running:
                # Handle events
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    else:
                        try:
                            self.main_window.handle_event(event)
                        except Exception as e:
                            print(f"Error handling event: {e}")
                            # Don't crash, just log the error
                
                # Update components
                try:
                    self.audio_engine.update()
                    self.track_controller.update()
                    self.main_window.update()
                except Exception as e:
                    print(f"Error updating components: {e}")
                
                # Render
                try:
                    self.main_window.render()
                    pygame.display.flip()
                except Exception as e:
                    print(f"Error rendering: {e}")
                
                # Control frame rate
                self.clock.tick(60)
                
        except KeyboardInterrupt:
            print("Keyboard interrupt received")
            self.running = False
        except Exception as e:
            print(f"Error in main loop: {e}")
            import traceback
            traceback.print_exc()
            self.running = False
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources before exit"""
        print("Cleaning up DJ Mixer resources...")
        
        # Clean up main window (including microphone analyzer)
        if hasattr(self, 'main_window'):
            self.main_window.cleanup()
        
        # Clean up audio engine
        if hasattr(self, 'audio_engine'):
            self.audio_engine.cleanup()
        
        # Save configuration
        if hasattr(self, 'config_manager'):
            self.config_manager.save_config()
        
        pygame.quit()