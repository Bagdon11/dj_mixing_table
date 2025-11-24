"""
Configuration Manager - Handles Application Settings

This module manages application configuration, keyboard mappings,
and user preferences for the DJ mixing table.
"""

import json
import os
import pygame
from typing import Dict, Any, Optional


class ConfigManager:
    """Manages application configuration and settings"""
    
    def __init__(self, config_file: str = "config.json"):
        """Initialize the configuration manager"""
        self.config_file = config_file
        self.config = self._load_default_config()
        self.load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration settings"""
        return {
            "audio": {
                "sample_rate": 44100,
                "buffer_size": 2048,
                "channels": 2,
                "master_volume": 1.0
            },
            "gui": {
                "window_width": 1400,
                "window_height": 800,
                "fullscreen": False,
                "fps": 60
            },
            "keyboard_mappings": {
                "play_track1": pygame.K_q,
                "play_track2": pygame.K_p,
                "stop_track1": pygame.K_a,
                "stop_track2": pygame.K_SEMICOLON,
                "oneshot_kick": pygame.K_z,
                "oneshot_snare": pygame.K_x,
                "oneshot_hihat": pygame.K_c,
                "oneshot_crash": pygame.K_v,
                "sync_bpm": pygame.K_s,
                "crossfader_left": pygame.K_LEFT,
                "crossfader_right": pygame.K_RIGHT,
                "eq_bass_up_track1": pygame.K_w,
                "eq_bass_down_track1": pygame.K_s,
                "eq_mid_up_track1": pygame.K_e,
                "eq_mid_down_track1": pygame.K_d,
                "eq_treble_up_track1": pygame.K_r,
                "eq_treble_down_track1": pygame.K_f,
                "eq_bass_up_track2": pygame.K_i,
                "eq_bass_down_track2": pygame.K_k,
                "eq_mid_up_track2": pygame.K_o,
                "eq_mid_down_track2": pygame.K_l,
                "eq_treble_up_track2": pygame.K_p,
                "eq_treble_down_track2": pygame.K_SEMICOLON
            },
            "tracks": {
                "auto_sync_bpm": True,
                "loop_enabled": True,
                "tempo_range": [0.5, 2.0]
            },
            "effects": {
                "eq_range": [-20.0, 20.0],
                "reverb_enabled": False,
                "filter_enabled": True
            },
            "library": {
                "default_path": "./music",
                "supported_formats": [".mp3", ".wav", ".flac", ".ogg"],
                "auto_scan": True
            }
        }
    
    def load_config(self) -> bool:
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                    # Merge with defaults (preserves new default keys)
                    self._merge_config(self.config, loaded_config)
                print(f"Configuration loaded from {self.config_file}")
                return True
            else:
                print("No config file found, using defaults")
                return False
        except Exception as e:
            print(f"Error loading config: {e}")
            return False
    
    def save_config(self) -> bool:
        """Save current configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            print(f"Configuration saved to {self.config_file}")
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def _merge_config(self, target: Dict[str, Any], source: Dict[str, Any]):
        """Recursively merge configuration dictionaries"""
        for key, value in source.items():
            if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                self._merge_config(target[key], value)
            else:
                target[key] = value
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """Get a configuration value using dot notation (e.g., 'audio.sample_rate')"""
        keys = key_path.split('.')
        current = self.config
        
        try:
            for key in keys:
                current = current[key]
            return current
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any) -> bool:
        """Set a configuration value using dot notation"""
        keys = key_path.split('.')
        current = self.config
        
        try:
            for key in keys[:-1]:
                if key not in current:
                    current[key] = {}
                current = current[key]
            current[keys[-1]] = value
            return True
        except Exception as e:
            print(f"Error setting config value {key_path}: {e}")
            return False
    
    def get_key_mappings(self) -> Dict[str, int]:
        """Get keyboard mappings"""
        return self.config.get("keyboard_mappings", {})
    
    def set_key_mapping(self, action: str, key_code: int) -> bool:
        """Set a keyboard mapping"""
        if "keyboard_mappings" not in self.config:
            self.config["keyboard_mappings"] = {}
        
        self.config["keyboard_mappings"][action] = key_code
        return True
    
    def get_audio_settings(self) -> Dict[str, Any]:
        """Get audio configuration settings"""
        return self.config.get("audio", {})
    
    def get_gui_settings(self) -> Dict[str, Any]:
        """Get GUI configuration settings"""
        return self.config.get("gui", {})
    
    def get_track_settings(self) -> Dict[str, Any]:
        """Get track configuration settings"""
        return self.config.get("tracks", {})
    
    def reset_to_defaults(self):
        """Reset configuration to default values"""
        self.config = self._load_default_config()
        print("Configuration reset to defaults")
    
    def validate_config(self) -> bool:
        """Validate current configuration"""
        try:
            # Check required sections
            required_sections = ["audio", "gui", "keyboard_mappings"]
            for section in required_sections:
                if section not in self.config:
                    print(f"Missing config section: {section}")
                    return False
            
            # Validate audio settings
            audio = self.config["audio"]
            if not isinstance(audio.get("sample_rate"), int) or audio["sample_rate"] <= 0:
                print("Invalid sample_rate")
                return False
            
            # Validate keyboard mappings
            mappings = self.config["keyboard_mappings"]
            for action, key_code in mappings.items():
                if not isinstance(key_code, int):
                    print(f"Invalid key mapping for {action}")
                    return False
            
            print("Configuration validation passed")
            return True
            
        except Exception as e:
            print(f"Configuration validation error: {e}")
            return False