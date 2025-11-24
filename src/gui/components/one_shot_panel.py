"""
One Shot Panel Widget - Programmable Sample Triggers

Provides buttons for triggering one-shot audio samples.
"""

import pygame
from typing import Tuple, Dict, Any, List, Optional


class OneShotButton:
    """Individual one-shot sample button"""
    
    def __init__(self, name: str, rect: pygame.Rect, sample_path: Optional[str] = None):
        """Initialize a one-shot button"""
        self.name = name
        self.rect = rect
        self.sample_path = sample_path
        self.is_pressed = False
        self.hover = False
        self.last_trigger_time = 0
    
    def contains_point(self, point: Tuple[int, int]) -> bool:
        """Check if point is within button area"""
        return self.rect.collidepoint(point)
    
    def trigger(self):
        """Trigger the one-shot sample"""
        current_time = pygame.time.get_ticks()
        self.last_trigger_time = current_time
        self.is_pressed = True
        return self.sample_path
    
    def update(self):
        """Update button state"""
        current_time = pygame.time.get_ticks()
        if self.is_pressed and current_time - self.last_trigger_time > 100:  # 100ms press visual
            self.is_pressed = False
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the one-shot button"""
        # Choose color based on state
        if self.is_pressed:
            color = theme['yellow']
            text_color = theme['background']
        elif self.hover:
            color = theme['accent']
            text_color = theme['text']
        else:
            color = theme['panel']
            text_color = theme['text']
        
        # Draw button background
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, theme['border'], self.rect, 2)
        
        # Draw button text with crisp neon effect
        text_surface = theme.create_crisp_neon_text(fonts['small'], self.name.upper(), text_color, 1)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class OneShotPanel:
    """Panel containing multiple one-shot sample buttons"""
    
    def __init__(self, rect: pygame.Rect, audio_callback=None):
        """Initialize the one-shot panel
        
        Args:
            rect: Panel rectangle
            audio_callback: Function to call with button name when triggered
        """
        self.rect = rect
        self.audio_callback = audio_callback
        
        # Create one-shot buttons
        self.buttons: List[OneShotButton] = []
        self._create_default_buttons()
    
    def _create_default_buttons(self):
        """Create default one-shot buttons"""
        button_width = 80
        button_height = 40
        buttons_per_row = 8
        gap = 10
        
        start_x = self.rect.x + gap
        start_y = self.rect.y + 40
        
        sample_names = [
            "Kick", "Snare", "Hi-Hat", "Crash", 
            "Clap", "Rim", "Tom", "Cymbal",
            "Air Horn", "Siren", "Drop", "Scratch",
            "Vocal 1", "Vocal 2", "FX 1", "FX 2"
        ]
        
        for i, name in enumerate(sample_names):
            row = i // buttons_per_row
            col = i % buttons_per_row
            
            x = start_x + col * (button_width + gap)
            y = start_y + row * (button_height + gap)
            
            button_rect = pygame.Rect(x, y, button_width, button_height)
            button = OneShotButton(name, button_rect)
            self.buttons.append(button)
    
    def on_mouse_down(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button down"""
        if button == 1:  # Left click
            for one_shot_button in self.buttons:
                if one_shot_button.contains_point(mouse_pos):
                    sample_path = one_shot_button.trigger()
                    # Trigger audio playback via callback
                    if self.audio_callback:
                        self.audio_callback(one_shot_button.name)
                    print(f"Triggered one-shot: {one_shot_button.name}")
                    break
    
    def on_mouse_up(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button up"""
        pass
    
    def on_mouse_motion(self, mouse_pos: Tuple[int, int]):
        """Handle mouse motion"""
        for button in self.buttons:
            button.hover = button.contains_point(mouse_pos)
    
    def update(self):
        """Update all buttons"""
        for button in self.buttons:
            button.update()
    
    def load_sample(self, button_name: str, sample_path: str):
        """Load a sample into a specific button"""
        for button in self.buttons:
            if button.name.lower() == button_name.lower():
                button.sample_path = sample_path
                break
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the one-shot panel"""
        # Draw panel title with crisp neon text
        title_surface = theme.create_crisp_neon_text(fonts['medium'], "ONE-SHOT SAMPLES", theme.TEXT_ACCENT, 2)
        title_rect = title_surface.get_rect(center=(self.rect.centerx, self.rect.y + 15))
        screen.blit(title_surface, title_rect)
        
        # Update and render all buttons
        for button in self.buttons:
            button.update()
            button.render(screen, fonts, theme)
    
    def update_layout(self, new_rect: pygame.Rect):
        """Update component layout when dragged/resized"""
        # Calculate offset from old position
        dx = new_rect.x - self.rect.x
        dy = new_rect.y - self.rect.y
        
        # Update main rect
        self.rect = new_rect
        
        # Recalculate all button positions from scratch based on new rect
        button_width = 80
        button_height = 25
        gap = 5
        buttons_per_row = max(1, (new_rect.width - 20) // (button_width + gap))
        start_x = new_rect.x + 10
        start_y = new_rect.y + 30  # Below title
        
        # Update all button positions
        for i, button in enumerate(self.buttons):
            row = i // buttons_per_row
            col = i % buttons_per_row
            
            x = start_x + col * (button_width + gap)
            y = start_y + row * (button_height + gap)
            
            button.rect = pygame.Rect(x, y, button_width, button_height)
            
        print(f"One-Shot Panel moved by ({dx}, {dy}) - {len(self.buttons)} buttons repositioned")
