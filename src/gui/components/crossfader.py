"""
Professional Crossfader Component

A smooth crossfader with adjustable curve settings for professional DJ mixing.
Essential for smooth transitions and scratch work.
"""

import pygame
import math
import numpy as np
from typing import Tuple, Callable, Optional


class CrossfaderWidget:
    """Professional crossfader with adjustable curve settings"""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        self.rect = pygame.Rect(x, y, width, height)
        self.position = 0.5  # Center position (0.0 = full left, 1.0 = full right)
        self.curve_type = "linear"  # linear, logarithmic, exponential, scratch
        self.curve_sharpness = 1.0  # Curve intensity (0.1 to 5.0)
        
        # Visual properties
        self.fader_height = height - 40  # Space for labels
        self.fader_width = 40
        self.track_width = 8
        self.knob_size = 20
        
        # Interaction state
        self.dragging = False
        self.hover = False
        
        # Callbacks
        self.on_change: Optional[Callable[[float, float], None]] = None  # position, mix_value
        
        # Calculate fader track rectangle
        self.track_rect = pygame.Rect(
            x + (width - self.track_width) // 2,
            y + 20,
            self.track_width,
            self.fader_height
        )
        
        # Curve presets
        self.curve_presets = {
            "linear": {"name": "Linear", "sharpness": 1.0},
            "smooth": {"name": "Smooth", "sharpness": 0.5},
            "sharp": {"name": "Sharp", "sharpness": 2.0},
            "scratch": {"name": "Scratch", "sharpness": 3.0},
            "cut": {"name": "Cut", "sharpness": 5.0}
        }
        
        print(f"Crossfader initialized at {x},{y} with {width}x{height}")
    
    def calculate_mix_value(self, position: float) -> Tuple[float, float]:
        """Calculate left/right mix values based on position and curve"""
        
        # Normalize position to -1.0 to 1.0 range
        normalized_pos = (position * 2.0) - 1.0
        
        if self.curve_type == "linear":
            # Linear crossfade
            left_gain = max(0.0, 1.0 - position)
            right_gain = max(0.0, position)
            
        elif self.curve_type == "smooth":
            # Smooth S-curve for musical transitions
            curve_pos = normalized_pos * self.curve_sharpness
            smoothed = math.tanh(curve_pos * 2.0) / 2.0 + 0.5
            left_gain = 1.0 - smoothed
            right_gain = smoothed
            
        elif self.curve_type == "sharp":
            # Sharp curve for quick cuts
            curve_pos = normalized_pos * self.curve_sharpness
            if curve_pos >= 0:
                right_gain = min(1.0, abs(curve_pos) ** (1.0 / self.curve_sharpness))
                left_gain = 1.0 - right_gain
            else:
                left_gain = min(1.0, abs(curve_pos) ** (1.0 / self.curve_sharpness))
                right_gain = 1.0 - left_gain
                
        elif self.curve_type == "scratch":
            # Scratch curve - very responsive in center, sharp cuts at edges
            center_zone = 0.1  # Size of center mixing zone
            if abs(normalized_pos) < center_zone:
                # Linear in center for smooth mixing
                center_pos = normalized_pos / center_zone
                left_gain = (1.0 - center_pos) / 2.0 + 0.25
                right_gain = (1.0 + center_pos) / 2.0 + 0.25
            else:
                # Sharp cuts outside center
                if normalized_pos > 0:
                    left_gain = 0.0
                    right_gain = 1.0
                else:
                    left_gain = 1.0
                    right_gain = 0.0
                    
        elif self.curve_type == "cut":
            # Instant cut - no mixing, just switches
            if position < 0.5:
                left_gain = 1.0
                right_gain = 0.0
            else:
                left_gain = 0.0
                right_gain = 1.0
        else:
            # Default to linear
            left_gain = 1.0 - position
            right_gain = position
        
        return left_gain, right_gain
    
    def set_curve_type(self, curve_type: str):
        """Set the crossfader curve type"""
        if curve_type in self.curve_presets:
            self.curve_type = curve_type
            self.curve_sharpness = self.curve_presets[curve_type]["sharpness"]
            print(f"Crossfader curve set to: {self.curve_presets[curve_type]['name']}")
            
            # Trigger callback with current position
            if self.on_change:
                left_gain, right_gain = self.calculate_mix_value(self.position)
                self.on_change(self.position, (left_gain, right_gain))
    
    def set_position(self, position: float):
        """Set crossfader position (0.0 to 1.0)"""
        self.position = max(0.0, min(1.0, position))
        
        # Trigger callback
        if self.on_change:
            left_gain, right_gain = self.calculate_mix_value(self.position)
            self.on_change(self.position, (left_gain, right_gain))
    
    def get_knob_position(self) -> Tuple[int, int]:
        """Calculate knob position based on fader position"""
        knob_y = self.track_rect.top + (1.0 - self.position) * (self.track_rect.height - self.knob_size)
        knob_x = self.track_rect.centerx - self.knob_size // 2
        return int(knob_x), int(knob_y)
    
    def on_mouse_down(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button down"""
        if button == 1:  # Left click
            knob_x, knob_y = self.get_knob_position()
            knob_rect = pygame.Rect(knob_x, knob_y, self.knob_size, self.knob_size)
            
            if knob_rect.collidepoint(mouse_pos) or self.track_rect.collidepoint(mouse_pos):
                self.dragging = True
                # Update position based on click
                self._update_position_from_mouse(mouse_pos)
                return True
        return False
    
    def on_mouse_up(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button up"""
        if button == 1:
            self.dragging = False
    
    def on_mouse_motion(self, mouse_pos: Tuple[int, int], mouse_rel: Tuple[int, int]):
        """Handle mouse motion"""
        # Check hover state
        knob_x, knob_y = self.get_knob_position()
        knob_rect = pygame.Rect(knob_x, knob_y, self.knob_size, self.knob_size)
        self.hover = knob_rect.collidepoint(mouse_pos) or self.track_rect.collidepoint(mouse_pos)
        
        # Update position if dragging
        if self.dragging:
            self._update_position_from_mouse(mouse_pos)
    
    def _update_position_from_mouse(self, mouse_pos: Tuple[int, int]):
        """Update fader position based on mouse position"""
        # Calculate position based on Y coordinate
        relative_y = mouse_pos[1] - self.track_rect.top
        position = 1.0 - (relative_y / self.track_rect.height)
        self.set_position(position)
    
    def render(self, screen: pygame.Surface, theme: dict):
        """Render the crossfader"""
        
        # Colors
        track_color = theme.get('secondary', (64, 64, 64))
        knob_color = theme.get('NEON_CYAN', (0, 255, 255)) if self.hover else theme.get('accent', (128, 128, 128))
        text_color = theme.get('text', (255, 255, 255))
        
        # Draw track background
        pygame.draw.rect(screen, track_color, self.track_rect)
        pygame.draw.rect(screen, theme.get('border', (100, 100, 100)), self.track_rect, 2)
        
        # Draw position markers
        marker_count = 5
        for i in range(marker_count):
            marker_y = self.track_rect.top + (i / (marker_count - 1)) * self.track_rect.height
            marker_x1 = self.track_rect.right + 2
            marker_x2 = marker_x1 + 8
            pygame.draw.line(screen, text_color, (marker_x1, marker_y), (marker_x2, marker_y), 2)
        
        # Draw center marker (highlighted)
        center_y = self.track_rect.centery
        pygame.draw.line(screen, theme.get('NEON_MAGENTA', (255, 0, 255)), 
                        (self.track_rect.right + 2, center_y), 
                        (self.track_rect.right + 12, center_y), 3)
        
        # Draw knob with enhanced visual feedback
        knob_x, knob_y = self.get_knob_position()
        knob_rect = pygame.Rect(knob_x, knob_y, self.knob_size, self.knob_size)
        
        # Enhanced knob appearance based on state
        if self.dragging:
            knob_color = (255, 255, 0)  # Bright yellow when actively dragging
            border_color = (255, 255, 255)  # White border
            border_width = 3
            glow_size = 8
        elif self.hover:
            knob_color = theme.get('NEON_CYAN', (0, 255, 255))  # Cyan when hovering
            border_color = (255, 255, 255)  # White border
            border_width = 2
            glow_size = 6
        else:
            knob_color = (200, 200, 200)  # Gray when idle
            border_color = (150, 150, 150)  # Gray border
            border_width = 1
            glow_size = 4
        
        # Glow effect with enhanced visibility
        if theme.get('NEON_CYAN'):
            glow_rect = knob_rect.inflate(glow_size, glow_size)
            glow_color = (*knob_color[:3], 80 if self.dragging else 50)
            pygame.draw.rect(screen, glow_color, glow_rect)
        
        pygame.draw.rect(screen, knob_color, knob_rect)
        pygame.draw.rect(screen, border_color, knob_rect, border_width)
        
        # Draw position indicator line on knob (more prominent)
        line_color = (0, 0, 0) if not self.dragging else (255, 255, 255)
        line_width = 3 if self.dragging else 2
        pygame.draw.line(screen, line_color, 
                        (knob_rect.left + 2, knob_rect.centery), 
                        (knob_rect.right - 2, knob_rect.centery), line_width)
        
        # Draw labels
        font = pygame.font.Font(None, 20)
        
        # Left label (A)
        left_label = font.render("A", True, text_color)
        screen.blit(left_label, (self.rect.left + 5, self.rect.bottom - 25))
        
        # Right label (B)
        right_label = font.render("B", True, text_color)
        screen.blit(right_label, (self.rect.right - 20, self.rect.bottom - 25))
        
        # Curve type label (top left)
        curve_label = font.render(f"Curve: {self.curve_presets.get(self.curve_type, {}).get('name', 'Linear')}", 
                                 True, text_color)
        screen.blit(curve_label, (self.rect.left, self.rect.top - 40))
        
        # Position indicator (top right, with more spacing and enhanced visibility)
        position_text = f"POS: {self.position:.3f}"
        pos_color = (255, 255, 0) if self.dragging else (255, 255, 255)  # Yellow when moving
        pos_font = pygame.font.Font(None, 24)  # Larger font
        pos_label = pos_font.render(position_text, True, pos_color)
        screen.blit(pos_label, (self.rect.right - 90, self.rect.top - 25))
        
        # Add a visual indicator for crossfader movement (arrow showing direction)
        if hasattr(self, 'last_position'):
            if self.position > self.last_position:
                # Moving right
                arrow_color = (255, 0, 255)  # Magenta for right
                arrow_points = [(self.rect.centerx + 20, self.rect.top - 15),
                               (self.rect.centerx + 30, self.rect.top - 10),
                               (self.rect.centerx + 20, self.rect.top - 5)]
                pygame.draw.polygon(screen, arrow_color, arrow_points)
            elif self.position < self.last_position:
                # Moving left  
                arrow_color = (0, 255, 255)  # Cyan for left
                arrow_points = [(self.rect.centerx - 20, self.rect.top - 15),
                               (self.rect.centerx - 30, self.rect.top - 10),
                               (self.rect.centerx - 20, self.rect.top - 5)]
                pygame.draw.polygon(screen, arrow_color, arrow_points)
        
        # Store position for next frame comparison
        self.last_position = self.position
        
        # Mix values display (smaller and cleaner)
        left_gain, right_gain = self.calculate_mix_value(self.position)
        
        # Create reasonably sized text for mix values
        small_font = pygame.font.Font(None, 20)  # Much smaller font
        mix_text_l = f"L: {left_gain:.2f}"
        mix_text_r = f"R: {right_gain:.2f}"
        
        # Color-coded text based on gain levels
        left_color = (0, 255, 255) if left_gain > 0.5 else (100, 150, 150)  # Cyan when dominant
        right_color = (255, 0, 255) if right_gain > 0.5 else (150, 100, 150)  # Magenta when dominant
        
        left_label = small_font.render(mix_text_l, True, left_color)
        right_label = small_font.render(mix_text_r, True, right_color)
        
        # Position labels compactly
        screen.blit(left_label, (self.rect.left, self.rect.bottom + 5))
        screen.blit(right_label, (self.rect.right - 50, self.rect.bottom + 5))
        
        # Small visual gain bars
        bar_width = 25  # Smaller bars
        bar_height = 8  # Much shorter bars
        bar_y = self.rect.bottom + 25
        
        # Left channel bar
        left_bar_rect = pygame.Rect(self.rect.left, bar_y, bar_width, bar_height)
        left_fill_width = int(bar_width * left_gain)
        left_fill_rect = pygame.Rect(self.rect.left, bar_y, left_fill_width, bar_height)
        
        # Simple background and fill
        pygame.draw.rect(screen, (40, 40, 40), left_bar_rect)  # Dark background
        pygame.draw.rect(screen, (0, 255, 255), left_fill_rect)   # Cyan fill
        pygame.draw.rect(screen, (100, 100, 100), left_bar_rect, 1)  # Thin border
        
        # Right channel bar
        right_bar_rect = pygame.Rect(self.rect.right - bar_width, bar_y, bar_width, bar_height)
        right_fill_width = int(bar_width * right_gain)
        right_fill_rect = pygame.Rect(self.rect.right - bar_width, bar_y, right_fill_width, bar_height)
        
        # Simple background and fill
        pygame.draw.rect(screen, (40, 40, 40), right_bar_rect)  # Dark background
        pygame.draw.rect(screen, (255, 0, 255), right_fill_rect)   # Magenta fill
        pygame.draw.rect(screen, (100, 100, 100), right_bar_rect, 1)  # Thin border
    
    def update_layout(self, new_rect: pygame.Rect):
        """Update component layout when dragged/resized"""
        # Calculate offset from old position
        dx = new_rect.x - self.rect.x
        dy = new_rect.y - self.rect.y
        
        # Update main rect
        self.rect = new_rect
        
        # Recalculate track rect based on new position
        self.track_rect = pygame.Rect(
            self.rect.x + 10, 
            self.rect.centery - 2, 
            self.rect.width - 20, 
            4
        )
        
        print(f"Crossfader moved by ({dx}, {dy})")