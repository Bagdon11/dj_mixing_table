"""
Volume Slider Widget - Track Volume Control

Provides visual volume control slider for each track.
"""

import pygame
import math
from typing import Tuple, Dict, Any, Optional


class VolumeSlider:
    """Vertical volume slider control"""
    
    def __init__(self, track_id: int, x: int, y: int, width: int = 20, height: int = 150):
        """Initialize a volume slider"""
        self.track_id = track_id
        self.rect = pygame.Rect(x, y, width, height)
        self.value = 1.0  # 0.0 to 1.0 (0% to 100%)
        self.is_dragging = False
        self.hover = False
        
        # Calculate slider components
        self.track_rect = pygame.Rect(x + width//4, y + 10, width//2, height - 20)
        self.handle_height = 15
        self.handle_width = width
    
    def contains_point(self, point: Tuple[int, int]) -> bool:
        """Check if point is within slider area"""
        return self.rect.collidepoint(point)
    
    def set_value_from_mouse(self, mouse_pos: Tuple[int, int]):
        """Set slider value based on mouse position"""
        # Calculate relative position within the track
        relative_y = mouse_pos[1] - self.track_rect.y
        track_height = self.track_rect.height
        
        # Invert y-axis (top = max volume, bottom = min volume)
        self.value = 1.0 - (relative_y / track_height)
        self.value = max(0.0, min(1.0, self.value))
    
    def get_handle_rect(self) -> pygame.Rect:
        """Get the current handle position rectangle"""
        # Calculate handle position based on value (inverted for visual representation)
        handle_y = self.track_rect.y + (1.0 - self.value) * (self.track_rect.height - self.handle_height)
        return pygame.Rect(
            self.rect.x, 
            int(handle_y), 
            self.handle_width, 
            self.handle_height
        )
    
    def on_mouse_down(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button down"""
        if button == 1 and self.contains_point(mouse_pos):  # Left click
            self.is_dragging = True
            self.set_value_from_mouse(mouse_pos)
    
    def on_mouse_up(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button up"""
        if button == 1:
            self.is_dragging = False
    
    def on_mouse_motion(self, mouse_pos: Tuple[int, int]):
        """Handle mouse motion"""
        self.hover = self.contains_point(mouse_pos)
        
        if self.is_dragging:
            self.set_value_from_mouse(mouse_pos)
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the volume slider with cyberpunk styling"""
        # Draw track background
        pygame.draw.rect(screen, theme.VOLUME_BG, self.track_rect)
        
        # Choose color based on track
        track_color = theme.NEON_CYAN if self.track_id == 1 else theme.NEON_MAGENTA
        theme.draw_neon_rect(screen, self.track_rect, track_color, 2, True)
        
        # Draw filled portion with glow effect
        if self.value > 0:
            fill_height = int(self.value * self.track_rect.height)
            fill_rect = pygame.Rect(
                self.track_rect.x,
                self.track_rect.y + self.track_rect.height - fill_height,
                self.track_rect.width,
                fill_height
            )
            pygame.draw.rect(screen, theme.VOLUME_FILL, fill_rect)
            theme.draw_neon_rect(screen, fill_rect, theme.VOLUME_FILL, 1, True)
        
        # Draw handle with cyberpunk glow
        handle_rect = self.get_handle_rect()
        handle_color = theme.VOLUME_HANDLE if self.hover or self.is_dragging else theme.TEXT_SECONDARY
        pygame.draw.rect(screen, handle_color, handle_rect)
        theme.draw_neon_rect(screen, handle_rect, handle_color, 2, True)
        
        # Draw volume percentage with cyberpunk styling
        volume_percent = int(self.value * 100)
        volume_surface = theme.create_neon_text(fonts['small'], f"{volume_percent}%", theme.TEXT_PRIMARY, 1)
        
        # Position text to the right of the slider
        text_x = self.rect.x + self.rect.width + 5
        text_y = self.rect.y + self.rect.height // 2
        text_rect = volume_surface.get_rect(midleft=(text_x, text_y))
        
        # Add background for better visibility
        text_bg_rect = text_rect.inflate(4, 2)
        pygame.draw.rect(screen, theme.PANEL_BG, text_bg_rect)
        theme.draw_neon_rect(screen, text_bg_rect, theme.GRID_LINE, 1, False)
        screen.blit(volume_surface, text_rect)
        
        # Draw track label with cyberpunk styling
        track_color = theme.NEON_CYAN if self.track_id == 1 else theme.NEON_MAGENTA
        track_surface = theme.create_neon_text(fonts['small'], f"T{self.track_id}", track_color, 1)
        label_rect = track_surface.get_rect(center=(self.rect.centerx, self.rect.y - 10))
        screen.blit(track_surface, label_rect)
    
    def update_layout(self, new_rect: pygame.Rect):
        """Update component layout when dragged/resized"""
        # Calculate offset from old position
        dx = new_rect.x - self.rect.x
        dy = new_rect.y - self.rect.y
        
        # Update main rect
        self.rect = new_rect
        
        # Recalculate track rect based on new position and size
        self.track_rect = pygame.Rect(
            self.rect.x + self.rect.width//4, 
            self.rect.y + 10, 
            self.rect.width//2, 
            self.rect.height - 20
        )
        
        print(f"Volume Slider {self.track_id} moved by ({dx}, {dy})")
