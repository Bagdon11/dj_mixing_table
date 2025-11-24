"""
Effects Panel Widget - Audio Effect Controls

Provides toggleable audio effects like flanger, phaser, reverb, delay, bitcrusher, etc.
"""

import pygame
from typing import Tuple, Dict, Any, List, Optional, Callable


class EffectButton:
    """Individual effect toggle button"""
    
    def __init__(self, name: str, rect: pygame.Rect, effect_id: str):
        """Initialize an effect button"""
        self.name = name
        self.rect = rect
        self.effect_id = effect_id
        self.is_active = False
        self.hover = False
        self.intensity = 0.5  # Default effect intensity (0.0 to 1.0)
    
    def contains_point(self, point: Tuple[int, int]) -> bool:
        """Check if point is within button area"""
        return self.rect.collidepoint(point)
    
    def toggle(self):
        """Toggle the effect on/off"""
        self.is_active = not self.is_active
        return self.is_active
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the effect button"""
        # Choose color based on state
        if self.is_active:
            color = theme.NEON_MAGENTA  # Active effect - bright magenta
            text_color = theme.TEXT_PRIMARY
            border_width = 3
        elif self.hover:
            color = theme.NEON_CYAN  # Hovering - cyan
            text_color = theme.TEXT_PRIMARY
            border_width = 2
        else:
            color = theme.PANEL_BG  # Inactive - dark panel
            text_color = (150, 150, 150)
            border_width = 1
        
        # Draw button background
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, theme.GRID_LINE[:3], self.rect, border_width)
        
        # Draw button text - use rect.center dynamically so it moves with the box
        center_x, center_y = self.rect.center
        text_surface = fonts['small'].render(self.name.upper(), True, text_color)
        text_rect = text_surface.get_rect(center=(center_x, center_y - 8))
        screen.blit(text_surface, text_rect)
        
        # Draw intensity indicator if active
        if self.is_active:
            intensity_text = f"{int(self.intensity * 100)}%"
            intensity_surface = fonts['tiny'].render(intensity_text, True, text_color)
            intensity_rect = intensity_surface.get_rect(center=(center_x, center_y + 8))
            screen.blit(intensity_surface, intensity_rect)


class IntensitySlider:
    """Slider for controlling effect intensity"""
    
    def __init__(self, rect: pygame.Rect, effect_button: EffectButton):
        """Initialize intensity slider"""
        self.rect = rect
        self.effect_button = effect_button
        self.dragging = False
        self.hover = False
    
    def contains_point(self, point: Tuple[int, int]) -> bool:
        """Check if point is within slider area"""
        return self.rect.collidepoint(point)
    
    def set_value_from_position(self, x: int):
        """Set intensity based on x position"""
        relative_x = max(0, min(self.rect.width, x - self.rect.x))
        self.effect_button.intensity = relative_x / self.rect.width
    
    def render(self, screen: pygame.Surface, theme):
        """Render the intensity slider"""
        if not self.effect_button.is_active:
            return  # Only show slider when effect is active
        
        # Draw slider background
        bg_color = (40, 40, 50)
        pygame.draw.rect(screen, bg_color, self.rect)
        pygame.draw.rect(screen, theme.GRID_LINE[:3], self.rect, 1)
        
        # Draw filled portion
        fill_width = int(self.rect.width * self.effect_button.intensity)
        if fill_width > 0:
            fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_width, self.rect.height)
            pygame.draw.rect(screen, theme.NEON_CYAN, fill_rect)
        
        # Draw handle
        handle_x = self.rect.x + fill_width
        handle_color = theme.NEON_MAGENTA if self.dragging or self.hover else theme.NEON_CYAN
        pygame.draw.circle(screen, handle_color, (handle_x, self.rect.centery), 6)
        
        # Debug: draw rect outline if hovering
        if self.hover:
            pygame.draw.rect(screen, (255, 255, 0), self.rect, 2)


class EffectsPanel:
    """Panel containing multiple audio effect controls"""
    
    def __init__(self, rect: pygame.Rect, track_id: int, effect_callback: Optional[Callable] = None):
        """Initialize the effects panel
        
        Args:
            rect: Panel rectangle
            track_id: Which track (1 or 2) these effects apply to
            effect_callback: Function to call when effect state changes
        """
        self.rect = rect
        self.track_id = track_id
        self.effect_callback = effect_callback
        
        # Create effect buttons
        self.buttons: List[EffectButton] = []
        self.sliders: List[IntensitySlider] = []
        self._create_default_effects()
        
        # Track which slider is being dragged
        self.dragging_slider = None
    
    def _create_default_effects(self):
        """Create default effect buttons"""
        button_width = 90
        button_height = 35
        slider_height = 15
        buttons_per_row = 3
        gap = 8
        row_gap = 10  # Extra gap between rows
        
        start_x = self.rect.x + gap
        start_y = self.rect.y + 40  # Below title with more space
        
        effects = [
            ("Flanger", "flanger"),
            ("Phaser", "phaser"),
            ("Reverb", "reverb"),
            ("Delay", "delay"),
            ("Bitcrush", "bitcrush"),
            ("Distortion", "distortion"),
        ]
        
        for i, (name, effect_id) in enumerate(effects):
            row = i // buttons_per_row
            col = i % buttons_per_row
            
            x = start_x + col * (button_width + gap)
            y = start_y + row * (button_height + slider_height + row_gap)
            
            # Create button
            button_rect = pygame.Rect(x, y, button_width, button_height)
            button = EffectButton(name, button_rect, effect_id)
            self.buttons.append(button)
            
            # Create slider below button
            slider_y = y + button_height + 3
            slider_rect = pygame.Rect(x, slider_y, button_width, slider_height)
            slider = IntensitySlider(slider_rect, button)
            self.sliders.append(slider)
    
    def on_mouse_down(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button down"""
        if button == 1:  # Left click
            # Check sliders first - BUT ONLY if their effect is active
            for i, slider in enumerate(self.sliders):
                if slider.effect_button.is_active and slider.contains_point(mouse_pos):
                    slider.dragging = True
                    self.dragging_slider = slider
                    slider.set_value_from_position(mouse_pos[0])
                    self._notify_effect_change(slider.effect_button)
                    print(f"✓ Track {self.track_id} - {slider.effect_button.name} slider grabbed")
                    return
            
            # Check buttons
            for i, effect_button in enumerate(self.buttons):
                if effect_button.contains_point(mouse_pos):
                    was_active = effect_button.is_active
                    effect_button.toggle()
                    self._notify_effect_change(effect_button)
                    print(f"✓ Track {self.track_id} - {effect_button.name}: {'ON' if effect_button.is_active else 'OFF'}")
                    break
    
    def on_mouse_up(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button up"""
        if button == 1 and self.dragging_slider:
            self.dragging_slider.dragging = False
            self.dragging_slider = None
    
    def on_mouse_motion(self, mouse_pos: Tuple[int, int], buttons_pressed: Tuple[bool, ...]):
        """Handle mouse motion"""
        # Update slider if dragging
        if self.dragging_slider and buttons_pressed[0]:
            self.dragging_slider.set_value_from_position(mouse_pos[0])
            self._notify_effect_change(self.dragging_slider.effect_button)
        
        # Update hover states for all components
        for button in self.buttons:
            button.hover = button.contains_point(mouse_pos)
        
        for slider in self.sliders:
            old_hover = slider.hover
            slider.hover = slider.contains_point(mouse_pos) and slider.effect_button.is_active
            # Debug: print when hover state changes
            if slider.hover != old_hover and slider.hover:
                print(f"Track {self.track_id} - Hovering slider: {slider.effect_button.name} at {mouse_pos}")
    
    def _notify_effect_change(self, effect_button: EffectButton):
        """Notify callback of effect state change"""
        if self.effect_callback:
            self.effect_callback(
                self.track_id,
                effect_button.effect_id,
                effect_button.is_active,
                effect_button.intensity
            )
    
    def update(self):
        """Update panel state"""
        pass
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the effects panel"""
        # Draw panel background
        pygame.draw.rect(screen, theme.PANEL_BG, self.rect)
        pygame.draw.rect(screen, theme.GRID_LINE[:3], self.rect, 2)
        
        # Draw panel title - use rect.center dynamically so it moves with the box
        title_text = f"EFFECTS - TRACK {self.track_id}"
        title_surface = fonts['medium'].render(title_text, True, theme.TEXT_ACCENT)
        title_rect = title_surface.get_rect(center=(self.rect.centerx, self.rect.y + 15))
        screen.blit(title_surface, title_rect)
        
        # Render all buttons and sliders
        active_count = 0
        for button in self.buttons:
            button.render(screen, fonts, theme)
            if button.is_active:
                active_count += 1
        
        slider_visible_count = 0
        for slider in self.sliders:
            if slider.effect_button.is_active:
                slider_visible_count += 1
            slider.render(screen, theme)
        
        # Debug info in corner
        if active_count > 0:
            debug_text = f"{active_count} active, {slider_visible_count} sliders"
            debug_surface = fonts['tiny'].render(debug_text, True, (100, 255, 100))
            screen.blit(debug_surface, (self.rect.x + 5, self.rect.bottom - 15))
    
    def update_layout(self, new_rect: pygame.Rect):
        """Update component layout when dragged/resized"""
        # Calculate offset
        dx = new_rect.x - self.rect.x
        dy = new_rect.y - self.rect.y
        
        # Update main rect
        self.rect = new_rect
        
        # Recalculate all button and slider positions - MUST MATCH _create_default_effects!
        button_width = 90
        button_height = 35
        slider_height = 15
        buttons_per_row = 3
        gap = 8
        row_gap = 10  # Extra gap between rows - MUST MATCH creation
        
        start_x = new_rect.x + gap
        start_y = new_rect.y + 40  # Below title with more space - MUST MATCH creation
        
        for i, (button, slider) in enumerate(zip(self.buttons, self.sliders)):
            row = i // buttons_per_row
            col = i % buttons_per_row
            
            x = start_x + col * (button_width + gap)
            y = start_y + row * (button_height + slider_height + row_gap)  # MUST MATCH creation
            
            button.rect = pygame.Rect(x, y, button_width, button_height)
            slider.rect = pygame.Rect(x, y + button_height + 3, button_width, slider_height)
        
        print(f"Effects Panel Track {self.track_id} moved by ({dx}, {dy}) - {len(self.buttons)} effects repositioned")
