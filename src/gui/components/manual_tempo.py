"""
Manual Tempo Control Panel for BPM Testing
Allows manual adjustment of track BPM for testing sync functionality
"""

import pygame
from typing import Tuple, Optional, Dict, Any

class ManualTempoPanel:
    """Manual tempo control panel for testing BPM sync"""
    
    def __init__(self, x: int, y: int, width: int = 300, height: int = 200):
        """Initialize the manual tempo control panel"""
        self.rect = pygame.Rect(x, y, width, height)
        self.track1_bpm = 120.0
        self.track2_bpm = 120.0
        self.original_track1_bpm = 120.0
        self.original_track2_bpm = 120.0
        
        # Slider controls
        self.track1_slider_rect = pygame.Rect(x + 20, y + 50, 200, 20)
        self.track2_slider_rect = pygame.Rect(x + 20, y + 120, 200, 20)
        
        # Button controls  
        self.sync_button_rect = pygame.Rect(x + 240, y + 80, 50, 30)
        self.reset_button_rect = pygame.Rect(x + 20, y + 160, 60, 25)
        
        # Dragging state
        self.dragging_track1 = False
        self.dragging_track2 = False
        
        # BPM range
        self.min_bpm = 60.0
        self.max_bpm = 200.0
        
        # Callbacks
        self.on_bpm_change = None  # Callback when BPM changes
        self.on_sync_request = None  # Callback when sync button is clicked
        
        # Visual feedback for tempo changes
        self.tempo_feedback_track1 = None  # (text, timestamp) for Track 1
        self.tempo_feedback_track2 = None  # (text, timestamp) for Track 2
        self.feedback_duration = 2.0  # Show feedback for 2 seconds
        
    def set_track_bpm(self, track_id: int, bpm: float, original_bpm: float):
        """Set the BPM for a track"""
        if track_id == 1:
            self.track1_bpm = bpm
            self.original_track1_bpm = original_bpm
        elif track_id == 2:
            self.track2_bpm = bpm
            self.original_track2_bpm = original_bpm
            
    def get_track_bpm(self, track_id: int) -> float:
        """Get the current BPM for a track"""
        return self.track1_bpm if track_id == 1 else self.track2_bpm
        
    def handle_event(self, event: pygame.event.Event) -> bool:
        """Handle mouse events for tempo control"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                mouse_pos = event.pos
                
                # Check Track 1 slider
                if self.track1_slider_rect.collidepoint(mouse_pos):
                    self.dragging_track1 = True
                    self._update_track1_bpm_from_mouse(mouse_pos[0])
                    return True
                    
                # Check Track 2 slider
                elif self.track2_slider_rect.collidepoint(mouse_pos):
                    self.dragging_track2 = True
                    self._update_track2_bpm_from_mouse(mouse_pos[0])
                    return True
                    
                # Check sync button
                elif self.sync_button_rect.collidepoint(mouse_pos):
                    if self.on_sync_request:
                        self.on_sync_request()
                    return True
                    
                # Check reset button
                elif self.reset_button_rect.collidepoint(mouse_pos):
                    self._reset_bpm()
                    return True
                    
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.dragging_track1 = False
                self.dragging_track2 = False
                
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging_track1:
                self._update_track1_bpm_from_mouse(event.pos[0])
                return True
            elif self.dragging_track2:
                self._update_track2_bpm_from_mouse(event.pos[0])
                return True
                
        return False
        
    def _update_track1_bpm_from_mouse(self, mouse_x: int):
        """Update Track 1 BPM based on mouse position"""
        slider_width = self.track1_slider_rect.width
        slider_left = self.track1_slider_rect.left
        
        # Calculate BPM from mouse position
        relative_x = max(0, min(slider_width, mouse_x - slider_left))
        percentage = relative_x / slider_width
        new_bpm = self.min_bpm + (self.max_bpm - self.min_bpm) * percentage
        
        if new_bpm != self.track1_bpm:
            self.track1_bpm = new_bpm
            if self.on_bpm_change:
                self.on_bpm_change(1, new_bpm)
            # Show visual feedback
            import time
            speed_percent = (new_bpm / self.original_track1_bpm) * 100 if self.original_track1_bpm > 0 else 100
            self.tempo_feedback_track1 = (f"Track 1: {speed_percent:.0f}% speed", time.time())
                
    def _update_track2_bpm_from_mouse(self, mouse_x: int):
        """Update Track 2 BPM based on mouse position"""
        slider_width = self.track2_slider_rect.width
        slider_left = self.track2_slider_rect.left
        
        # Calculate BPM from mouse position
        relative_x = max(0, min(slider_width, mouse_x - slider_left))
        percentage = relative_x / slider_width
        new_bpm = self.min_bpm + (self.max_bpm - self.min_bpm) * percentage
        
        if new_bpm != self.track2_bpm:
            self.track2_bpm = new_bpm
            if self.on_bpm_change:
                self.on_bpm_change(2, new_bpm)
            # Show visual feedback
            import time
            speed_percent = (new_bpm / self.original_track2_bpm) * 100 if self.original_track2_bpm > 0 else 100
            self.tempo_feedback_track2 = (f"Track 2: {speed_percent:.0f}% speed", time.time())
                
    def _reset_bpm(self):
        """Reset BPM to original values"""
        if self.track1_bpm != self.original_track1_bpm:
            self.track1_bpm = self.original_track1_bpm
            if self.on_bpm_change:
                self.on_bpm_change(1, self.track1_bpm)
                
        if self.track2_bpm != self.original_track2_bpm:
            self.track2_bpm = self.original_track2_bpm
            if self.on_bpm_change:
                self.on_bpm_change(2, self.track2_bpm)
                
    def draw(self, surface: pygame.Surface, theme: Any, fonts: Dict[str, pygame.font.Font]):
        """Draw the manual tempo control panel"""
        import time
        current_time = time.time()
        
        # Panel background
        panel_color = (20, 20, 30, 200)  # Semi-transparent dark blue
        panel_surface = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        panel_surface.fill(panel_color)
        surface.blit(panel_surface, self.rect.topleft)
        
        # Panel border
        border_color = (0, 255, 255)  # Cyan
        pygame.draw.rect(surface, border_color, self.rect, 2)
        
        # Title
        title_text = "Manual Tempo Control"
        title_surface = theme.create_neon_text(fonts['medium'], title_text, (255, 255, 255), 1)
        title_rect = title_surface.get_rect(centerx=self.rect.centerx, top=self.rect.top + 10)
        surface.blit(title_surface, title_rect)
        
        # Track 1 controls
        track1_label = f"Track 1: {self.track1_bpm:.1f} BPM"
        track1_surface = theme.create_neon_text(fonts['small'], track1_label, (255, 255, 255), 1)
        track1_rect = track1_surface.get_rect(left=self.rect.left + 20, top=self.rect.top + 35)
        surface.blit(track1_surface, track1_rect)
        
        # Track 1 slider
        self._draw_slider(surface, self.track1_slider_rect, self.track1_bpm, (255, 100, 100))
        
        # Track 2 controls
        track2_label = f"Track 2: {self.track2_bpm:.1f} BPM"
        track2_surface = theme.create_neon_text(fonts['small'], track2_label, (255, 255, 255), 1)
        track2_rect = track2_surface.get_rect(left=self.rect.left + 20, top=self.rect.top + 105)
        surface.blit(track2_surface, track2_rect)
        
        # Track 2 slider
        self._draw_slider(surface, self.track2_slider_rect, self.track2_bpm, (100, 255, 100))
        
        # Sync button
        sync_color = (255, 255, 0) if self.sync_button_rect.collidepoint(pygame.mouse.get_pos()) else (200, 200, 0)
        pygame.draw.rect(surface, sync_color, self.sync_button_rect)
        pygame.draw.rect(surface, (255, 255, 255), self.sync_button_rect, 1)
        
        sync_text = "SYNC"
        sync_surface = theme.create_neon_text(fonts['tiny'], sync_text, (0, 0, 0), 1)
        sync_text_rect = sync_surface.get_rect(center=self.sync_button_rect.center)
        surface.blit(sync_surface, sync_text_rect)
        
        # Reset button
        reset_color = (150, 150, 150) if self.reset_button_rect.collidepoint(pygame.mouse.get_pos()) else (100, 100, 100)
        pygame.draw.rect(surface, reset_color, self.reset_button_rect)
        pygame.draw.rect(surface, (255, 255, 255), self.reset_button_rect, 1)
        
        reset_text = "RESET"
        reset_surface = theme.create_neon_text(fonts['tiny'], reset_text, (255, 255, 255), 1)
        reset_text_rect = reset_surface.get_rect(center=self.reset_button_rect.center)
        surface.blit(reset_surface, reset_text_rect)
        
        # Draw tempo feedback overlays
        self._draw_tempo_feedback(surface, theme, fonts, current_time)
        
    def _draw_slider(self, surface: pygame.Surface, slider_rect: pygame.Rect, bpm: float, color: Tuple[int, int, int]):
        """Draw a BPM slider"""
        # Slider track
        pygame.draw.rect(surface, (60, 60, 60), slider_rect)
        pygame.draw.rect(surface, (150, 150, 150), slider_rect, 1)
        
        # Calculate slider position
        percentage = (bpm - self.min_bpm) / (self.max_bpm - self.min_bpm)
        slider_x = slider_rect.left + int(percentage * slider_rect.width)
        
        # Slider handle
        handle_rect = pygame.Rect(slider_x - 5, slider_rect.top - 2, 10, slider_rect.height + 4)
        pygame.draw.rect(surface, color, handle_rect)
        pygame.draw.rect(surface, (255, 255, 255), handle_rect, 1)
        
    def move(self, dx: int, dy: int):
        """Move the panel by the specified offset"""
        self.rect.move_ip(dx, dy)
        self.track1_slider_rect.move_ip(dx, dy)
        self.track2_slider_rect.move_ip(dx, dy)
        self.sync_button_rect.move_ip(dx, dy)
        self.reset_button_rect.move_ip(dx, dy)

    def update_layout(self, new_rect: pygame.Rect):
        """Called by the layout editor when the panel's rect changes.
        Recompute internal control positions relative to the new rect so
        sliders/buttons stay in the expected places inside the panel.
        """
        # Update main rect
        self.rect = pygame.Rect(new_rect)

        # Recompute internal control positions relative to self.rect
        left = self.rect.left
        top = self.rect.top
        width = self.rect.width
        height = self.rect.height

        # Maintain same margins as constructor: 20px left, track1 at +50, track2 at +120
        self.track1_slider_rect = pygame.Rect(left + 20, top + 50, max(20, width - 80), 20)
        self.track2_slider_rect = pygame.Rect(left + 20, top + 120, max(20, width - 80), 20)

        # Place sync button near right side, keep same size
        self.sync_button_rect = pygame.Rect(left + width - 60, top + 80, 50, 30)
        # Reset button left-aligned near bottom
        self.reset_button_rect = pygame.Rect(left + 20, top + height - 35, 60, 25)

        # Ensure dragging flags are reset
        self.dragging_track1 = False
        self.dragging_track2 = False
        
    def _draw_tempo_feedback(self, surface: pygame.Surface, theme: Any, fonts: Dict[str, pygame.font.Font], current_time: float):
        """Draw tempo change feedback overlays"""
        # Track 1 feedback
        if self.tempo_feedback_track1:
            text, timestamp = self.tempo_feedback_track1
            age = current_time - timestamp
            if age < self.feedback_duration:
                # Fade out effect
                alpha = max(0, 255 * (1 - age / self.feedback_duration))
                feedback_color = (255, 255, 100, int(alpha))  # Yellow with fade
                
                feedback_surface = theme.create_neon_text(fonts['small'], text, feedback_color[:3], 1)
                feedback_rect = feedback_surface.get_rect(centerx=self.track1_slider_rect.centerx, 
                                                        bottom=self.track1_slider_rect.top - 5)
                
                # Semi-transparent background for readability
                bg_rect = pygame.Rect(feedback_rect.left - 5, feedback_rect.top - 2, 
                                    feedback_rect.width + 10, feedback_rect.height + 4)
                bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
                bg_surface.fill((0, 0, 0, int(alpha * 0.7)))
                surface.blit(bg_surface, bg_rect.topleft)
                
                surface.blit(feedback_surface, feedback_rect)
            else:
                self.tempo_feedback_track1 = None
                
        # Track 2 feedback
        if self.tempo_feedback_track2:
            text, timestamp = self.tempo_feedback_track2
            age = current_time - timestamp
            if age < self.feedback_duration:
                # Fade out effect
                alpha = max(0, 255 * (1 - age / self.feedback_duration))
                feedback_color = (100, 255, 100, int(alpha))  # Green with fade
                
                feedback_surface = theme.create_neon_text(fonts['small'], text, feedback_color[:3], 1)
                feedback_rect = feedback_surface.get_rect(centerx=self.track2_slider_rect.centerx, 
                                                        bottom=self.track2_slider_rect.top - 5)
                
                # Semi-transparent background for readability
                bg_rect = pygame.Rect(feedback_rect.left - 5, feedback_rect.top - 2, 
                                    feedback_rect.width + 10, feedback_rect.height + 4)
                bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
                bg_surface.fill((0, 0, 0, int(alpha * 0.7)))
                surface.blit(bg_surface, bg_rect.topleft)
                
                surface.blit(feedback_surface, feedback_rect)
            else:
                self.tempo_feedback_track2 = None