"""
Professional BPM Synchronization System
Automatically matches tempo between tracks for seamless mixing
"""

import pygame
from typing import Dict, Optional, Tuple, Callable
import math

class BPMSyncPanel:
    """Professional BPM synchronization control panel"""
    
    def __init__(self, x: int, y: int, width: int = 200, height: int = 120):
        """Initialize BPM sync panel"""
        self.rect = pygame.Rect(x, y, width, height)
        
        # Sync state
        self.auto_sync_enabled = True
        self.sync_mode = "FASTER"  # FASTER, SLOWER, MANUAL
        self.master_track = None  # Which track is the tempo master
        
        # Track BPMs
        self.track1_bpm = 120.0
        self.track2_bpm = 120.0
        self.track1_original_bpm = 120.0
        self.track2_original_bpm = 120.0
        
        # Sync callback (will be set by main window)
        self.sync_callback = None
        
        # UI Elements
        button_width = 60
        button_height = 25
        spacing = 10
        
        self.buttons = {
            'auto_sync': pygame.Rect(x + spacing, y + 30, button_width, button_height),
            'sync_1_to_2': pygame.Rect(x + spacing, y + 60, button_width, button_height),
            'sync_2_to_1': pygame.Rect(x + button_width + spacing * 2, y + 60, button_width, button_height),
            'reset_sync': pygame.Rect(x + spacing, y + 90, button_width * 2 + spacing, button_height)
        }
        
        # Button states
        self.button_states = {key: False for key in self.buttons.keys()}
        
        # BPM difference tolerance for auto-sync
        self.sync_tolerance = 0.5  # BPM
        
    def set_track_bpm(self, track_id: int, bpm: float, is_original: bool = False):
        """Set BPM for a track"""
        if track_id == 1:
            self.track1_bpm = bpm
            if is_original:
                self.track1_original_bpm = bpm
        elif track_id == 2:
            self.track2_bpm = bpm
            if is_original:
                self.track2_original_bpm = bpm
        
        # Auto-sync if enabled and both tracks are loaded
        if self.auto_sync_enabled and self.track1_bpm > 0 and self.track2_bpm > 0:
            self._perform_auto_sync()
    
    def _perform_auto_sync(self):
        """Perform automatic BPM synchronization"""
        bpm_diff = abs(self.track1_bpm - self.track2_bpm)
        
        # Only sync if difference is significant
        if bpm_diff < self.sync_tolerance:
            return
            
        if self.sync_mode == "FASTER":
            # Match slower track to faster track
            if self.track1_bpm > self.track2_bpm:
                self._sync_track_to_bpm(2, self.track1_bpm)
                self.master_track = 1
            elif self.track2_bpm > self.track1_bpm:
                self._sync_track_to_bpm(1, self.track2_bpm)
                self.master_track = 2
        elif self.sync_mode == "SLOWER":
            # Match faster track to slower track
            if self.track1_bpm < self.track2_bpm:
                self._sync_track_to_bpm(2, self.track1_bpm)
                self.master_track = 1
            elif self.track2_bpm < self.track1_bpm:
                self._sync_track_to_bpm(1, self.track2_bpm)
                self.master_track = 2
    
    def _sync_track_to_bpm(self, track_id: int, target_bpm: float):
        """Sync a specific track to target BPM"""
        if self.sync_callback:
            self.sync_callback(track_id, target_bpm)
            print(f"Auto-syncing Track {track_id} to {target_bpm:.1f} BPM")
    
    def sync_track_manually(self, source_track: int, target_track: int):
        """Manually sync one track to another"""
        if source_track == 1 and target_track == 2:
            self._sync_track_to_bpm(2, self.track1_bpm)
            self.master_track = 1
        elif source_track == 2 and target_track == 1:
            self._sync_track_to_bpm(1, self.track2_bpm)
            self.master_track = 2
        print(f"Manual sync: Track {target_track} → Track {source_track} ({self.get_master_bpm():.1f} BPM)")
    
    def reset_sync(self):
        """Reset all tracks to their original BPMs"""
        if self.sync_callback:
            self.sync_callback(1, self.track1_original_bpm)
            self.sync_callback(2, self.track2_original_bpm)
        self.master_track = None
        print("BPM sync reset - tracks restored to original tempos")
    
    def get_master_bpm(self) -> float:
        """Get the current master BPM"""
        if self.master_track == 1:
            return self.track1_bpm
        elif self.master_track == 2:
            return self.track2_bpm
        return max(self.track1_bpm, self.track2_bpm)
    
    def get_pitch_adjustment(self, track_id: int) -> float:
        """Get pitch adjustment percentage for a track"""
        if track_id == 1:
            original = self.track1_original_bpm
            current = self.track1_bpm
        else:
            original = self.track2_original_bpm
            current = self.track2_bpm
        
        if original > 0:
            return ((current - original) / original) * 100.0
        return 0.0
    
    def handle_mouse_down(self, pos: Tuple[int, int], button: int) -> bool:
        """Handle mouse down events"""
        if button != 1:  # Only handle left clicks
            return False
        
        for btn_name, btn_rect in self.buttons.items():
            if btn_rect.collidepoint(pos):
                self.button_states[btn_name] = True
                
                if btn_name == 'auto_sync':
                    self.auto_sync_enabled = not self.auto_sync_enabled
                    if self.auto_sync_enabled:
                        self._perform_auto_sync()
                elif btn_name == 'sync_1_to_2':
                    self.sync_track_manually(1, 2)
                elif btn_name == 'sync_2_to_1':
                    self.sync_track_manually(2, 1)
                elif btn_name == 'reset_sync':
                    self.reset_sync()
                
                return True
        return False
    
    def handle_mouse_up(self, pos: Tuple[int, int], button: int) -> bool:
        """Handle mouse up events"""
        if button != 1:
            return False
        
        for btn_name in self.buttons.keys():
            self.button_states[btn_name] = False
        return False
    
    def update_layout(self, new_rect: pygame.Rect):
        """Update panel layout when moved/resized by layout editor"""
        old_rect = self.rect
        self.rect = new_rect
        
        # Recalculate button positions relative to new rect
        button_width = 60
        button_height = 25
        spacing = 10
        
        self.buttons = {
            'auto_sync': pygame.Rect(new_rect.x + spacing, new_rect.y + 30, button_width, button_height),
            'sync_1_to_2': pygame.Rect(new_rect.x + spacing, new_rect.y + 60, button_width, button_height),
            'sync_2_to_1': pygame.Rect(new_rect.x + button_width + spacing * 2, new_rect.y + 60, button_width, button_height),
            'reset_sync': pygame.Rect(new_rect.x + spacing, new_rect.y + 90, button_width * 2 + spacing, button_height)
        }
        
        print(f"BPM Sync Panel moved by ({new_rect.x - old_rect.x}, {new_rect.y - old_rect.y}) - buttons repositioned")
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the BPM sync panel"""
        # Draw panel background
        pygame.draw.rect(screen, theme.PANEL_BG, self.rect)
        pygame.draw.rect(screen, theme.ACCENT_LINE, self.rect, 2)
        
        # Title with crisp neon text
        title_surface = theme.create_crisp_neon_text(fonts['small'], "BPM SYNC", theme.TEXT_ACCENT, 2)
        title_rect = title_surface.get_rect(center=(self.rect.centerx, self.rect.y + 12))
        screen.blit(title_surface, title_rect)
        
        # BPM Display
        bpm_text = f"T1: {self.track1_bpm:.1f} | T2: {self.track2_bpm:.1f}"
        if self.master_track:
            bpm_text += f" | Master: T{self.master_track}"
        
        bpm_surface = theme.create_crisp_neon_text(fonts['tiny'], bpm_text, theme.TEXT_PRIMARY, 1)
        bpm_rect = bpm_surface.get_rect(centerx=self.rect.centerx, y=self.rect.y + 22)
        screen.blit(bpm_surface, bpm_rect)
        
        # Draw buttons
        self._draw_button(screen, 'auto_sync', "AUTO" if self.auto_sync_enabled else "MANUAL", 
                         fonts, theme, active=self.auto_sync_enabled)
        self._draw_button(screen, 'sync_1_to_2', "1→2", fonts, theme)
        self._draw_button(screen, 'sync_2_to_1', "2→1", fonts, theme)
        self._draw_button(screen, 'reset_sync', "RESET", fonts, theme)
    
    def _draw_button(self, screen: pygame.Surface, btn_name: str, text: str,
                    fonts: Dict[str, pygame.font.Font], theme, active: bool = False):
        """Draw a single button"""
        btn_rect = self.buttons[btn_name]
        is_pressed = self.button_states[btn_name]
        
        # Button background
        if active:
            color = theme.NEON_GREEN
        elif is_pressed:
            color = theme.BUTTON_ACTIVE
        else:
            color = theme.BUTTON_IDLE
        
        pygame.draw.rect(screen, color, btn_rect)
        pygame.draw.rect(screen, theme.ACCENT_LINE, btn_rect, 1)
        
        # Button text
        text_color = theme.BACKGROUND if active else theme.TEXT_PRIMARY
        text_surface = fonts['tiny'].render(text, True, text_color)
        text_rect = text_surface.get_rect(center=btn_rect.center)
        screen.blit(text_surface, text_rect)