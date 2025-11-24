"""
EQ Panel Widget - Equalizer Control Interface

Provides visual controls for High, Mid, and Bass frequency adjustment with kill switches.
"""

import pygame
import math
from typing import Tuple, Dict, Any, List, Optional


class EQKnob:
    """Professional EQ knob control with frequency range"""
    
    def __init__(self, name: str, x: int, y: int, radius: int = 30, freq_range: str = ""):
        """Initialize a professional EQ knob"""
        self.name = name
        self.center = (x, y)
        self.radius = radius
        self.freq_range = freq_range  # Frequency range description
        self.value = 0.0  # -1.0 to 1.0 (maps to -20dB to +20dB)
        self.is_dragging = False
        self.hover = False
        self.gain_db = 0.0  # Current gain in dB
    
    def contains_point(self, point: Tuple[int, int]) -> bool:
        """Check if point is within knob area"""
        dx = point[0] - self.center[0]
        dy = point[1] - self.center[1]
        return (dx * dx + dy * dy) <= (self.radius * self.radius)
    
    def set_value_from_mouse(self, mouse_pos: Tuple[int, int]):
        """Set knob value based on mouse position"""
        dx = mouse_pos[0] - self.center[0]
        dy = mouse_pos[1] - self.center[1]
        angle = math.atan2(dy, dx)
        
        # Limit rotation range to 270 degrees (3/4 circle)
        # From -135° to +135° (270° total range)
        min_angle = -3 * math.pi / 4  # -135°
        max_angle = 3 * math.pi / 4   # +135°
        
        # Normalize angle to -π to π range
        while angle > math.pi:
            angle -= 2 * math.pi
        while angle < -math.pi:
            angle += 2 * math.pi
        
        # Clamp angle to our restricted range
        angle = max(min_angle, min(max_angle, angle))
        
        # Convert angle to value (-1.0 to 1.0)
        angle_range = max_angle - min_angle
        normalized = (angle - min_angle) / angle_range
        self.value = (normalized - 0.5) * 2.0  # -1.0 to 1.0
        self.value = max(-1.0, min(1.0, self.value))
        
        # Calculate gain in dB (professional range: -20dB to +20dB)
        self.gain_db = self.value * 20.0
        
    def get_linear_gain(self) -> float:
        """Get linear gain value for audio processing"""
        # Convert dB to linear gain: gain = 10^(dB/20)
        return 10.0 ** (self.gain_db / 20.0)
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the professional EQ knob with frequency range display"""
        # Draw knob background with professional styling
        knob_color = theme.EQ_KNOB_GLOW if self.hover else theme.EQ_KNOB_BASE
        pygame.draw.circle(screen, theme.EQ_KNOB_BASE, self.center, self.radius)
        
        # Draw professional neon glow ring
        theme.draw_neon_circle(screen, self.center, self.radius, knob_color, 3, True)
        
        # Draw professional tick marks with better visibility
        tick_radius = self.radius + 15
        tick_length = 10
        
        # Draw precise tick marks for professional use
        for i, angle_deg in enumerate([-135, -90, -45, 0, 45, 90, 135]):
            angle_rad = math.radians(angle_deg)
            start_x = self.center[0] + tick_radius * math.cos(angle_rad)
            start_y = self.center[1] + tick_radius * math.sin(angle_rad)
            end_x = self.center[0] + (tick_radius + tick_length) * math.cos(angle_rad)
            end_y = self.center[1] + (tick_radius + tick_length) * math.sin(angle_rad)
            
            # Professional color coding: center (0dB) is bright, extremes are red
            if i == 3:  # Center (0dB)
                tick_color = theme.NEON_YELLOW
                thickness = 4
            elif i == 0 or i == 6:  # -20dB and +20dB extremes
                tick_color = theme.NEON_RED
                thickness = 3
            else:
                tick_color = theme.GRID_LINE
                thickness = 2
            
            pygame.draw.line(screen, tick_color, (start_x, start_y), (end_x, end_y), thickness)
        
        # Calculate current angle for value indicator
        min_angle = -3 * math.pi / 4  # -135°
        max_angle = 3 * math.pi / 4   # +135°
        angle_range = max_angle - min_angle
        current_angle = min_angle + (self.value + 1.0) / 2.0 * angle_range
        
        # Draw professional value indicator (pointer) with gain-based color
        indicator_length = self.radius - 10
        end_x = self.center[0] + indicator_length * math.cos(current_angle)
        end_y = self.center[1] + indicator_length * math.sin(current_angle)
        
        # Color-code the pointer based on gain level
        if abs(self.gain_db) < 1.0:  # Near unity gain
            pointer_color = theme.NEON_GREEN
        elif abs(self.gain_db) > 15.0:  # Extreme gain/cut
            pointer_color = theme.NEON_RED
        else:
            pointer_color = theme.NEON_YELLOW
        
        pygame.draw.line(screen, pointer_color, self.center, (end_x, end_y), 6)
        
        # Draw center dot with glow
        pygame.draw.circle(screen, pointer_color, self.center, 8)
        
        # Draw precise dB value in the center with auto neon text
        db_text = f"{self.gain_db:+.1f}dB"
        value_surface = theme.create_auto_neon_text(fonts['small'], db_text, theme.TEXT_PRIMARY)
        value_rect = value_surface.get_rect(center=self.center)
        
        # Professional background for value display
        value_bg_rect = value_rect.inflate(12, 8)
        pygame.draw.rect(screen, theme.PANEL_BG, value_bg_rect)
        theme.draw_neon_rect(screen, value_bg_rect, pointer_color, 1, False)
        screen.blit(value_surface, value_rect)
        
        # Draw frequency band label with range
        label_x = self.center[0] - self.radius - 80
        label_y = self.center[1] - 10
        
        # Band name (High/Mid/Bass) with auto neon text
        band_surface = theme.create_auto_neon_text(fonts['medium'], self.name.upper(), theme.TEXT_ACCENT)
        band_rect = band_surface.get_rect(midright=(label_x, label_y))
        screen.blit(band_surface, band_rect)
        
        # Frequency range with auto neon text
        freq_surface = theme.create_auto_neon_text(fonts['small'], self.freq_range, theme.TEXT_SECONDARY)
        freq_rect = freq_surface.get_rect(midright=(label_x, label_y + 15))
        screen.blit(freq_surface, freq_rect)


class EQPanel:
    """Professional 3-Band EQ control panel with frequency isolation"""
    
    def __init__(self, track_id: int, rect: pygame.Rect):
        """Initialize the professional EQ panel"""
        self.track_id = track_id
        self.rect = rect
        
        # Professional 3-band EQ (High, Mid, Bass)
        knob_radius = 30  # Larger professional knobs
        knob_spacing = 80  # Professional spacing
        start_y = rect.y + 70  # Leave room for title and frequency labels
        
        # Create professional 3-band EQ knobs
        self.knobs: List[EQKnob] = [
            EQKnob("High", rect.centerx, start_y, knob_radius, freq_range="10kHz+"),
            EQKnob("Mid", rect.centerx, start_y + knob_spacing, knob_radius, freq_range="1-10kHz"),
            EQKnob("Bass", rect.centerx, start_y + knob_spacing * 2, knob_radius, freq_range="<1kHz")
        ]
        
        # Kill switches for each band
        kill_switch_x = rect.centerx + 60
        self.kill_switches = {
            "High": {"pos": (kill_switch_x, start_y), "active": False},
            "Mid": {"pos": (kill_switch_x, start_y + knob_spacing), "active": False},
            "Bass": {"pos": (kill_switch_x, start_y + knob_spacing * 2), "active": False}
        }
        
        self.active_knob: Optional[EQKnob] = None
        
        # EQ processing parameters
        self.eq_gains = {"High": 1.0, "Mid": 1.0, "Bass": 1.0}  # Linear gain values
        self.frequency_ranges = {
            "High": {"low_freq": 10000, "high_freq": 22050},  # 10kHz to Nyquist
            "Mid": {"low_freq": 1000, "high_freq": 10000},    # 1kHz to 10kHz
            "Bass": {"low_freq": 20, "high_freq": 1000}       # 20Hz to 1kHz
        }
    
    def on_mouse_down(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button down for knobs and kill switches"""
        if button == 1:  # Left click
            # Check kill switches first
            for band_name, switch_data in self.kill_switches.items():
                switch_rect = pygame.Rect(switch_data["pos"][0] - 15, switch_data["pos"][1] - 10, 30, 20)
                if switch_rect.collidepoint(mouse_pos):
                    # Toggle kill switch
                    switch_data["active"] = not switch_data["active"]
                    print(f"🔇 EQ KILL: {band_name} {'ON' if switch_data['active'] else 'OFF'}")
                    return
            
            # Check knobs
            for knob in self.knobs:
                if knob.contains_point(mouse_pos):
                    knob.is_dragging = True
                    self.active_knob = knob
                    knob.set_value_from_mouse(mouse_pos)
                    # Update EQ gain for this band
                    self.eq_gains[knob.name] = knob.get_linear_gain()
                    print(f"🎚️ EQ {knob.name}: {knob.gain_db:+.1f}dB (Gain: {knob.get_linear_gain():.2f})")
                    break
    
    def on_mouse_up(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button up"""
        if button == 1:
            for knob in self.knobs:
                knob.is_dragging = False
            self.active_knob = None
    
    def on_mouse_motion(self, mouse_pos: Tuple[int, int]):
        """Handle mouse motion for knobs and hover states"""
        # Update hover states for knobs
        for knob in self.knobs:
            knob.hover = knob.contains_point(mouse_pos)
        
        # Update active knob value
        if self.active_knob and self.active_knob.is_dragging:
            self.active_knob.set_value_from_mouse(mouse_pos)
            # Update EQ gain in real-time
            self.eq_gains[self.active_knob.name] = self.active_knob.get_linear_gain()
    
    def get_eq_gains(self) -> Dict[str, float]:
        """Get current EQ gain values (linear, 0.0 to 2.0+)"""
        gains = {}
        for knob in self.knobs:
            # Apply kill switch - if active, gain = 0.0 (complete cut)
            if self.kill_switches[knob.name]["active"]:
                gains[knob.name.lower()] = 0.0
            else:
                gains[knob.name.lower()] = knob.get_linear_gain()
        return gains
    
    def get_eq_values(self) -> Dict[str, float]:
        """Get current EQ values as a dictionary (for compatibility)"""
        return {knob.name.lower(): knob.value for knob in self.knobs}
    
    def set_eq_value(self, freq_band: str, value: float):
        """Set EQ value for a specific frequency band"""
        for knob in self.knobs:
            if knob.name.lower() == freq_band.lower():
                knob.value = max(-1.0, min(1.0, value))
                knob.gain_db = knob.value * 20.0
                self.eq_gains[knob.name] = knob.get_linear_gain()
                break
                
    def reset_eq(self):
        """Reset all EQ bands to unity gain (0dB)"""
        for knob in self.knobs:
            knob.value = 0.0
            knob.gain_db = 0.0
        for switch_data in self.kill_switches.values():
            switch_data["active"] = False
        self.eq_gains = {"High": 1.0, "Mid": 1.0, "Low": 1.0}
        print(f"🔄 EQ Reset: Track {self.track_id}")
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the professional 3-band EQ panel"""
        # Draw professional panel title with auto neon text
        title_color = theme.NEON_PURPLE if self.track_id == 1 else theme.NEON_ORANGE
        title_surface = theme.create_auto_neon_text(fonts['large'], f"3-BAND EQ", title_color)
        title_rect = title_surface.get_rect(center=(self.rect.centerx, self.rect.y + 20))
        screen.blit(title_surface, title_rect)
        
        # Draw track indicator with auto neon text
        track_surface = theme.create_auto_neon_text(fonts['medium'], f"DECK {self.track_id}", theme.TEXT_ACCENT)
        track_rect = track_surface.get_rect(center=(self.rect.centerx, self.rect.y + 45))
        screen.blit(track_surface, track_rect)
        
        # Render all knobs
        for knob in self.knobs:
            knob.render(screen, fonts, theme)
        
        # Render kill switches
        for band_name, switch_data in self.kill_switches.items():
            pos = switch_data["pos"]
            active = switch_data["active"]
            
            # Draw kill switch button
            switch_rect = pygame.Rect(pos[0] - 15, pos[1] - 10, 30, 20)
            
            if active:
                # Active kill switch - bright red
                pygame.draw.rect(screen, theme.NEON_RED, switch_rect)
                pygame.draw.rect(screen, (255, 255, 255), switch_rect, 2)
                switch_text = "KILL"
                text_color = (0, 0, 0)
            else:
                # Inactive kill switch - dark
                pygame.draw.rect(screen, (40, 40, 40), switch_rect)
                pygame.draw.rect(screen, theme.GRID_LINE, switch_rect, 1)
                switch_text = "KILL"
                text_color = theme.TEXT_PRIMARY
            
            # Draw kill switch text with auto neon
            kill_surface = theme.create_auto_neon_text(fonts['tiny'], switch_text, text_color)
            kill_rect = kill_surface.get_rect(center=pos)
            screen.blit(kill_surface, kill_rect)
    
    def update_layout(self, new_rect: pygame.Rect):
        """Update component layout when dragged/resized"""
        # Calculate offset from old position
        dx = new_rect.x - self.rect.x
        dy = new_rect.y - self.rect.y
        
        # Update main rect
        self.rect = new_rect
        
        # Recalculate knob and kill switch positions from scratch
        knob_radius = 30
        knob_spacing = 80
        start_y = new_rect.y + 70
        kill_switch_x = new_rect.centerx + 60
        
        # Update all knob positions (they use center coordinates)
        for i, knob in enumerate(self.knobs):
            knob.center = (new_rect.centerx, start_y + i * knob_spacing)
            
        # Update kill switch positions
        band_names = ["High", "Mid", "Bass"]
        for i, band_name in enumerate(band_names):
            self.kill_switches[band_name]["pos"] = (kill_switch_x, start_y + i * knob_spacing)
            
        print(f"EQ Panel {self.track_id} moved by ({dx}, {dy}) - knobs and kill switches repositioned")
