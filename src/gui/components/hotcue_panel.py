"""
Hot Cue Panel Widget - Professional DJ Cue Points and Loop Controls

Provides 8 hot cue buttons per deck with loop controls for professional DJ mixing.
"""

import pygame
import math
from typing import Dict, List, Optional, Tuple, Any


class HotCueButton:
    """Professional hot cue button with storage and triggering"""
    
    def __init__(self, cue_id: int, x: int, y: int, width: int = 40, height: int = 30, callback=None):
        """Initialize a hot cue button"""
        self.cue_id = cue_id
        self.rect = pygame.Rect(x, y, width, height)
        self.position = None  # Track position in seconds
        self.is_set = False
        self.is_pressed = False
        self.hover = False
        self.color = None  # Will be assigned dynamically
        self.callback = callback  # Callback for when cue is set/cleared
        
        # Color cycle for different cues (cyberpunk theme)
        self.colors = [
            (255, 0, 128),   # Neon Pink
            (0, 255, 255),   # Cyan  
            (255, 128, 0),   # Orange
            (128, 255, 0),   # Lime
            (255, 255, 0),   # Yellow
            (255, 0, 255),   # Magenta
            (0, 128, 255),   # Blue
            (255, 64, 64),   # Red
        ]
        self.color = self.colors[cue_id % len(self.colors)]
    
    def set_cue(self, position: float):
        """Set cue point at position (seconds)"""
        self.position = position
        self.is_set = True
        print(f"Hot Cue {self.cue_id + 1} set at {position:.2f}s")
        if self.callback:
            self.callback()
    
    def clear_cue(self):
        """Clear the cue point"""
        self.position = None
        self.is_set = False
        print(f"Hot Cue {self.cue_id + 1} cleared")
        if self.callback:
            self.callback()
    
    def trigger(self) -> Optional[float]:
        """Trigger the cue point, return position if set"""
        if self.is_set and self.position is not None:
            print(f"Hot Cue {self.cue_id + 1} triggered: {self.position:.2f}s")
            return self.position
        return None


class LoopControls:
    """Professional loop control system"""
    
    def __init__(self, x: int, y: int):
        """Initialize loop controls"""
        self.x = x
        self.y = y
        
        # Loop parameters
        self.loop_in = None      # Loop start position (seconds)
        self.loop_out = None     # Loop end position (seconds)
        self.loop_length = 4.0   # Loop length in beats (default 4 beats)
        self.is_looping = False
        self.loop_enabled = False
        
        # Available loop lengths (in beats)
        self.loop_lengths = [0.125, 0.25, 0.5, 1, 2, 4, 8, 16, 32]
        self.loop_length_index = 5  # Default to 4 beats
        
        # UI elements
        button_width = 35
        button_height = 25
        button_spacing = 40
        
        self.buttons = {
            'loop_in': pygame.Rect(x, y, button_width, button_height),
            'loop_out': pygame.Rect(x + button_spacing, y, button_width, button_height),
            'auto_loop': pygame.Rect(x + button_spacing * 2, y, button_width, button_height),
            'loop_length_down': pygame.Rect(x, y + 30, 15, 20),
            'loop_length_up': pygame.Rect(x + 20, y + 30, 15, 20),
            'reloop': pygame.Rect(x + button_spacing * 3, y, button_width, button_height)
        }
        
        # Button states
        self.button_states = {
            'loop_in': False,
            'loop_out': False, 
            'auto_loop': False,
            'reloop': False
        }
    
    def set_loop_in(self, position: float):
        """Set loop in point"""
        self.loop_in = position
        print(f"Loop In set at {position:.2f}s")
    
    def set_loop_out(self, position: float):
        """Set loop out point"""
        self.loop_out = position
        if self.loop_in is not None:
            print(f"Loop Out set at {position:.2f}s (Length: {position - self.loop_in:.2f}s)")
    
    def toggle_auto_loop(self, current_position: float, bpm: float):
        """Toggle automatic loop based on current BPM"""
        if not self.is_looping:
            # Calculate loop length in seconds based on BPM
            beats_per_second = bpm / 60.0
            loop_duration = self.loop_lengths[self.loop_length_index] / beats_per_second
            
            self.loop_in = current_position
            self.loop_out = current_position + loop_duration
            self.is_looping = True
            self.loop_enabled = True
            print(f"Auto Loop: {self.loop_lengths[self.loop_length_index]} beats ({loop_duration:.2f}s)")
        else:
            self.is_looping = False
            self.loop_enabled = False
            print("Loop disabled")
    
    def adjust_loop_length(self, direction: int):
        """Adjust loop length (direction: -1 for shorter, +1 for longer)"""
        old_index = self.loop_length_index
        self.loop_length_index = max(0, min(len(self.loop_lengths) - 1, 
                                           self.loop_length_index + direction))
        
        if self.loop_length_index != old_index:
            self.loop_length = self.loop_lengths[self.loop_length_index]
            print(f"Loop length: {self.loop_length} beats")
    
    def check_loop_position(self, current_position: float) -> Optional[float]:
        """Check if we need to loop back, return loop position if needed"""
        if (self.is_looping and self.loop_enabled and 
            self.loop_in is not None and self.loop_out is not None):
            if current_position >= self.loop_out:
                return self.loop_in
        return None


class HotCuePanel:
    """Professional Hot Cue and Loop Control Panel"""
    
    def __init__(self, track_id: int, rect: pygame.Rect, hot_cue_callback=None):
        """Initialize the hot cue panel"""
        self.track_id = track_id
        self.rect = rect
        self.hot_cue_callback = hot_cue_callback
        
        # Create 8 hot cue buttons in a 2x4 grid
        button_width = 40
        button_height = 30
        button_spacing_x = 45
        button_spacing_y = 35
        start_x = rect.x + 10
        start_y = rect.y + 30
        
        self.hot_cues: List[HotCueButton] = []
        for i in range(8):
            row = i // 4
            col = i % 4
            x = start_x + col * button_spacing_x
            y = start_y + row * button_spacing_y
            self.hot_cues.append(HotCueButton(i, x, y, button_width, button_height, 
                                            callback=self.hot_cue_callback))
        
        # Loop controls positioned below hot cues
        loop_y = start_y + 2 * button_spacing_y + 10
        self.loop_controls = LoopControls(start_x, loop_y)
        
        # Track controller reference (will be set by main window)
        self.track_controller = None
    
    def handle_mouse_down(self, pos: Tuple[int, int], button: int):
        """Handle mouse down events"""
        if button != 1:  # Only left click
            return
        
        # Check hot cue buttons
        for cue in self.hot_cues:
            if cue.rect.collidepoint(pos):
                cue.is_pressed = True
                
                if cue.is_set:
                    # Trigger existing cue
                    position = cue.trigger()
                    if position is not None and self.track_controller:
                        self.track_controller.seek_track(self.track_id, position)
                else:
                    # Set new cue at current position
                    if self.track_controller:
                        current_pos = self._get_current_position()
                        if current_pos is not None:
                            cue.set_cue(current_pos)
                return
        
        # Check loop control buttons
        loop_buttons = self.loop_controls.buttons
        
        if loop_buttons['loop_in'].collidepoint(pos):
            if self.track_controller:
                current_pos = self._get_current_position()
                if current_pos is not None:
                    self.loop_controls.set_loop_in(current_pos)
        
        elif loop_buttons['loop_out'].collidepoint(pos):
            if self.track_controller:
                current_pos = self._get_current_position()
                if current_pos is not None:
                    self.loop_controls.set_loop_out(current_pos)
        
        elif loop_buttons['auto_loop'].collidepoint(pos):
            if self.track_controller:
                current_pos = self._get_current_position()
                bpm = self._get_current_bpm()
                if current_pos is not None and bpm > 0:
                    self.loop_controls.toggle_auto_loop(current_pos, bpm)
        
        elif loop_buttons['loop_length_down'].collidepoint(pos):
            self.loop_controls.adjust_loop_length(-1)
        
        elif loop_buttons['loop_length_up'].collidepoint(pos):
            self.loop_controls.adjust_loop_length(1)
        
        elif loop_buttons['reloop'].collidepoint(pos):
            if self.loop_controls.loop_in is not None and self.track_controller:
                self.track_controller.seek_track(self.track_id, self.loop_controls.loop_in)
    
    def handle_mouse_up(self, pos: Tuple[int, int], button: int):
        """Handle mouse up events"""
        if button != 1:
            return
        
        # Release all hot cue buttons
        for cue in self.hot_cues:
            cue.is_pressed = False
    
    def handle_mouse_motion(self, pos: Tuple[int, int]):
        """Handle mouse motion for hover effects"""
        # Update hover states for hot cues
        for cue in self.hot_cues:
            cue.hover = cue.rect.collidepoint(pos)
    
    def handle_key_down(self, key: int) -> bool:
        """Handle keyboard shortcuts for hot cues"""
        # Number keys 1-8 for hot cues
        if pygame.K_1 <= key <= pygame.K_8:
            cue_index = key - pygame.K_1
            if cue_index < len(self.hot_cues):
                cue = self.hot_cues[cue_index]
                
                # Check for modifiers
                keys = pygame.key.get_pressed()
                if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
                    # Shift + number: Clear cue
                    cue.clear_cue()
                else:
                    # Number: Trigger or set cue
                    if cue.is_set:
                        position = cue.trigger()
                        if position is not None and self.track_controller:
                            self.track_controller.seek_track(self.track_id, position)
                    else:
                        if self.track_controller:
                            current_pos = self._get_current_position()
                            if current_pos is not None:
                                cue.set_cue(current_pos)
                return True
        
        # Loop control shortcuts
        elif key == pygame.K_i:  # I for loop in
            if self.track_controller:
                current_pos = self._get_current_position()
                if current_pos is not None:
                    self.loop_controls.set_loop_in(current_pos)
            return True
        
        elif key == pygame.K_o:  # O for loop out
            if self.track_controller:
                current_pos = self._get_current_position()
                if current_pos is not None:
                    self.loop_controls.set_loop_out(current_pos)
            return True
        
        elif key == pygame.K_l:  # L for auto loop
            if self.track_controller:
                current_pos = self._get_current_position()
                bpm = self._get_current_bpm()
                if current_pos is not None and bpm > 0:
                    self.loop_controls.toggle_auto_loop(current_pos, bpm)
            return True
        
        return False
    
    def update(self):
        """Update loop position checking"""
        if self.track_controller:
            current_pos = self._get_current_position()
            if current_pos is not None:
                loop_pos = self.loop_controls.check_loop_position(current_pos)
                if loop_pos is not None:
                    self.track_controller.seek_track(self.track_id, loop_pos)
    
    def _get_current_position(self) -> Optional[float]:
        """Get current track position in seconds"""
        if self.track_controller and hasattr(self.track_controller, 'audio_engine'):
            if self.track_id in self.track_controller.audio_engine.tracks:
                track = self.track_controller.audio_engine.tracks[self.track_id]
                return track.position
        return None
    
    def _get_current_bpm(self) -> float:
        """Get current track BPM"""
        if self.track_controller and hasattr(self.track_controller, 'audio_engine'):
            if self.track_id in self.track_controller.audio_engine.tracks:
                track = self.track_controller.audio_engine.tracks[self.track_id]
                return getattr(track, 'bpm', 120.0)
        return 120.0
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the hot cue panel"""
        # Draw panel background
        pygame.draw.rect(screen, theme['panel'], self.rect)
        pygame.draw.rect(screen, theme['border'], self.rect, 2)
        
        # Draw title with crisp neon text
        title_surface = theme.create_crisp_neon_text(fonts['medium'], f"HOT CUES & LOOPS - DECK {self.track_id}", theme.TEXT_ACCENT, 2)
        title_rect = title_surface.get_rect(centerx=self.rect.centerx, y=self.rect.y + 5)
        screen.blit(title_surface, title_rect)
        
        # Draw hot cue buttons
        for cue in self.hot_cues:
            self._draw_hot_cue_button(screen, cue, fonts, theme)
        
        # Draw loop controls
        self._draw_loop_controls(screen, fonts, theme)
    
    def _draw_hot_cue_button(self, screen: pygame.Surface, cue: HotCueButton, 
                           fonts: Dict[str, pygame.font.Font], theme):
        """Draw a single hot cue button"""
        # Button background
        if cue.is_set:
            # Active cue - use cue color
            button_color = cue.color
            if cue.is_pressed:
                button_color = tuple(min(255, c + 50) for c in button_color)
        else:
            # Empty cue - dark background
            button_color = theme['background']
            if cue.hover:
                button_color = theme['border']
        
        pygame.draw.rect(screen, button_color, cue.rect)
        
        # Button border
        border_color = theme['accent'] if cue.hover or cue.is_pressed else theme['border']
        pygame.draw.rect(screen, border_color, cue.rect, 2)
        
        # Button label
        label = str(cue.cue_id + 1)
        text_color = theme.TEXT_PRIMARY if cue.is_set else theme.TEXT_SECONDARY
        text_surface = theme.create_auto_neon_text(fonts['small'], label, text_color)
        text_rect = text_surface.get_rect(center=cue.rect.center)
        screen.blit(text_surface, text_rect)
        
        # Position indicator for set cues with auto neon text
        if cue.is_set and cue.position is not None:
            pos_text = f"{cue.position:.1f}s"
            pos_surface = theme.create_auto_neon_text(fonts['tiny'], pos_text, text_color)
            pos_rect = pos_surface.get_rect(centerx=cue.rect.centerx, y=cue.rect.bottom - 12)
            screen.blit(pos_surface, pos_rect)
    
    def _draw_loop_controls(self, screen: pygame.Surface, 
                          fonts: Dict[str, pygame.font.Font], theme):
        """Draw loop control elements"""
        # Loop controls title
        loop_title = fonts['small'].render("LOOP CONTROLS", True, theme['accent'])
        title_y = self.loop_controls.y - 20
        title_rect = loop_title.get_rect(x=self.loop_controls.x, y=title_y)
        screen.blit(loop_title, title_rect)
        
        # Loop control buttons
        buttons = self.loop_controls.buttons
        
        # Loop In button
        in_color = theme['accent'] if self.loop_controls.loop_in else theme['background']
        pygame.draw.rect(screen, in_color, buttons['loop_in'])
        pygame.draw.rect(screen, theme['border'], buttons['loop_in'], 2)
        in_text = fonts['tiny'].render("IN", True, theme['text'])
        in_rect = in_text.get_rect(center=buttons['loop_in'].center)
        screen.blit(in_text, in_rect)
        
        # Loop Out button  
        out_color = theme['accent'] if self.loop_controls.loop_out else theme['background']
        pygame.draw.rect(screen, out_color, buttons['loop_out'])
        pygame.draw.rect(screen, theme['border'], buttons['loop_out'], 2)
        out_text = fonts['tiny'].render("OUT", True, theme['text'])
        out_rect = out_text.get_rect(center=buttons['loop_out'].center)
        screen.blit(out_text, out_rect)
        
        # Auto Loop button
        auto_color = theme['neon_green'] if self.loop_controls.is_looping else theme['background']
        pygame.draw.rect(screen, auto_color, buttons['auto_loop'])
        pygame.draw.rect(screen, theme['border'], buttons['auto_loop'], 2)
        auto_text = fonts['tiny'].render("LOOP", True, theme['text'])
        auto_rect = auto_text.get_rect(center=buttons['auto_loop'].center)
        screen.blit(auto_text, auto_rect)
        
        # Reloop button
        pygame.draw.rect(screen, theme['background'], buttons['reloop'])
        pygame.draw.rect(screen, theme['border'], buttons['reloop'], 2)
        reloop_text = fonts['tiny'].render("RE", True, theme['text'])
        reloop_rect = reloop_text.get_rect(center=buttons['reloop'].center)
        screen.blit(reloop_text, reloop_rect)
        
        # Loop length controls
        pygame.draw.rect(screen, theme['background'], buttons['loop_length_down'])
        pygame.draw.rect(screen, theme['border'], buttons['loop_length_down'], 1)
        down_text = fonts['tiny'].render("-", True, theme['text'])
        down_rect = down_text.get_rect(center=buttons['loop_length_down'].center)
        screen.blit(down_text, down_rect)
        
        pygame.draw.rect(screen, theme['background'], buttons['loop_length_up'])
        pygame.draw.rect(screen, theme['border'], buttons['loop_length_up'], 1)
        up_text = fonts['tiny'].render("+", True, theme['text'])
        up_rect = up_text.get_rect(center=buttons['loop_length_up'].center)
        screen.blit(up_text, up_rect)
        
        # Current loop length display
        length_text = f"{self.loop_controls.loop_lengths[self.loop_controls.loop_length_index]} beats"
        length_surface = fonts['tiny'].render(length_text, True, theme['text'])
        length_rect = length_surface.get_rect(x=self.loop_controls.x + 40, 
                                            y=self.loop_controls.y + 35)
        screen.blit(length_surface, length_rect)
        
        # Loop status info
        if self.loop_controls.loop_in is not None:
            in_text = f"In: {self.loop_controls.loop_in:.1f}s"
            in_surface = fonts['tiny'].render(in_text, True, theme['text'])
            in_rect = in_surface.get_rect(x=self.loop_controls.x, y=self.loop_controls.y + 55)
            screen.blit(in_surface, in_rect)
        
        if self.loop_controls.loop_out is not None:
            out_text = f"Out: {self.loop_controls.loop_out:.1f}s"
            out_surface = fonts['tiny'].render(out_text, True, theme['text'])
            out_rect = out_surface.get_rect(x=self.loop_controls.x + 80, y=self.loop_controls.y + 55)
            screen.blit(out_surface, out_rect)
    
    def update_layout(self, new_rect: pygame.Rect):
        """Update component layout when dragged/resized"""
        # Calculate offset from old position
        dx = new_rect.x - self.rect.x
        dy = new_rect.y - self.rect.y
        
        # Update main rect
        self.rect = new_rect
        
        # Recalculate hot cue button positions from scratch based on new rect
        button_width = 40
        button_height = 30
        button_spacing_x = 45
        button_spacing_y = 35
        start_x = new_rect.x + 10
        start_y = new_rect.y + 30
        
        # Update all hot cue button positions
        for i, cue in enumerate(self.hot_cues):
            row = i // 4
            col = i % 4
            x = start_x + col * button_spacing_x
            y = start_y + row * button_spacing_y
            cue.rect = pygame.Rect(x, y, button_width, button_height)
            
        # Update loop controls position
        loop_y = start_y + 2 * button_spacing_y + 10
        self.loop_controls.x = start_x
        self.loop_controls.y = loop_y
        
        # Update all loop control button positions
        button_width_loop = 35
        button_height_loop = 25
        button_spacing = 40
        
        self.loop_controls.buttons = {
            'loop_in': pygame.Rect(start_x, loop_y, button_width_loop, button_height_loop),
            'loop_out': pygame.Rect(start_x + button_spacing, loop_y, button_width_loop, button_height_loop),
            'auto_loop': pygame.Rect(start_x + button_spacing * 2, loop_y, button_width_loop, button_height_loop),
            'loop_length_down': pygame.Rect(start_x, loop_y + 30, 15, 20),
            'loop_length_up': pygame.Rect(start_x + 20, loop_y + 30, 15, 20),
            'reloop': pygame.Rect(start_x + button_spacing * 3, loop_y, button_width_loop, button_height_loop)
        }
        
        print(f"Hot Cue Panel {self.track_id} moved by ({dx}, {dy}) - buttons and loop controls repositioned")