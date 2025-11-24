"""
EQ Visualization Overlay - Real-time EQ Frequency Response Curve

Shows a dynamic curve overlay on waveforms that visualizes how EQ settings
affect different frequency bands in real-time.
"""

import pygame
import numpy as np
from typing import Tuple, Dict, Any, Optional
import math


class EQVisualizer:
    """Real-time EQ frequency response visualization overlay"""
    
    def __init__(self, track_id: int, rect: pygame.Rect):
        """Initialize the EQ visualizer overlay"""
        self.track_id = track_id
        self.rect = rect
        
        # EQ settings (in dB, -20 to +20)
        self.eq_settings = {
            'bass': 0.0,     # Low frequencies (< 300Hz)
            'mid': 0.0,      # Mid frequencies (300Hz - 3kHz)
            'high': 0.0,     # High frequencies (> 3kHz)
            'treble': 0.0    # Alias for high
        }
        
        # Frequency bands for visualization (Hz)
        self.frequency_bands = {
            'sub_bass': 60,      # Sub bass
            'bass': 150,         # Bass
            'low_mid': 400,      # Low midrange
            'mid': 1000,         # Midrange
            'high_mid': 2500,    # High midrange
            'presence': 5000,    # Presence
            'brilliance': 10000, # Brilliance
            'air': 15000         # Air
        }
        
        # Visual settings
        self.show_overlay = True
        self.overlay_opacity = 0.7
        self.curve_thickness = 2
        self.grid_opacity = 0.3
        
        # Animation
        self.animation_speed = 0.1
        self.current_curve = None
        self.target_curve = None
        
    def update_eq_settings(self, eq_settings: Dict[str, float]):
        """Update EQ settings and recalculate frequency response"""
        self.eq_settings.update(eq_settings)
        self._calculate_frequency_response()
    
    def set_eq_band(self, band: str, gain_db: float):
        """Set individual EQ band gain"""
        if band in self.eq_settings:
            self.eq_settings[band] = max(-20.0, min(20.0, gain_db))
            self._calculate_frequency_response()
    
    def _calculate_frequency_response(self):
        """Calculate the EQ frequency response curve"""
        # Create frequency array (logarithmic scale, 20Hz to 20kHz)
        frequencies = np.logspace(np.log10(20), np.log10(20000), 200)
        response = np.zeros_like(frequencies)
        
        # Apply EQ bands with realistic frequency response curves
        for freq in frequencies:
            gain = 0.0
            
            # Bass (< 300Hz) - Low shelf filter
            if freq <= 300:
                bass_gain = self.eq_settings.get('bass', 0.0)
                # Smooth transition using a shelf filter response
                shelf_factor = 1.0 / (1.0 + (freq / 80.0) ** 2)
                gain += bass_gain * shelf_factor
            
            # Mid (300Hz - 3kHz) - Bell filter
            elif 300 < freq <= 3000:
                mid_gain = self.eq_settings.get('mid', 0.0)
                # Bell curve centered at 1kHz
                center_freq = 1000.0
                q_factor = 0.7  # Quality factor
                bell_factor = 1.0 / (1.0 + ((freq - center_freq) / (center_freq / q_factor)) ** 2)
                gain += mid_gain * bell_factor
            
            # High/Treble (> 3kHz) - High shelf filter
            else:
                high_gain = max(self.eq_settings.get('high', 0.0), self.eq_settings.get('treble', 0.0))
                # High shelf filter
                shelf_factor = (freq / 3000.0) ** 2 / (1.0 + (freq / 3000.0) ** 2)
                gain += high_gain * shelf_factor
            
            # Convert frequency index to response array index
            freq_index = int((np.log10(freq) - np.log10(20)) / (np.log10(20000) - np.log10(20)) * (len(response) - 1))
            if 0 <= freq_index < len(response):
                response[freq_index] = gain
        
        # Smooth the response curve
        self.target_curve = self._smooth_curve(response)
        
        # Initialize current curve if not set
        if self.current_curve is None:
            self.current_curve = self.target_curve.copy()
    
    def _smooth_curve(self, curve: np.ndarray, window_size: int = 5) -> np.ndarray:
        """Apply smoothing to the frequency response curve"""
        if len(curve) < window_size:
            return curve
        
        # Simple moving average smoothing
        smoothed = np.zeros_like(curve)
        half_window = window_size // 2
        
        for i in range(len(curve)):
            start = max(0, i - half_window)
            end = min(len(curve), i + half_window + 1)
            smoothed[i] = np.mean(curve[start:end])
        
        return smoothed
    
    def update_layout(self, new_rect: pygame.Rect):
        """Update layout when parent component is moved/resized"""
        self.rect = new_rect
    
    def animate_update(self):
        """Animate the curve transition for smooth visual updates"""
        if self.current_curve is None or self.target_curve is None:
            return
        
        # Smoothly interpolate between current and target curves
        diff = self.target_curve - self.current_curve
        self.current_curve += diff * self.animation_speed
    
    def render_overlay(self, screen: pygame.Surface, waveform_rect: pygame.Rect, theme, fonts: Dict[str, pygame.font.Font]):
        """Render the EQ visualization overlay on the waveform"""
        if not self.show_overlay or self.current_curve is None:
            return
        
        # Create overlay surface with transparency
        overlay_surface = pygame.Surface((waveform_rect.width, waveform_rect.height), pygame.SRCALPHA)
        
        # Choose colors based on track
        if self.track_id == 1:
            curve_color = theme.NEON_CYAN
            grid_color = (*theme.NEON_CYAN[:3], int(255 * self.grid_opacity))
        else:
            curve_color = theme.NEON_MAGENTA
            grid_color = (*theme.NEON_MAGENTA[:3], int(255 * self.grid_opacity))
        
        # Draw frequency grid lines
        self._draw_frequency_grid(overlay_surface, waveform_rect, grid_color, fonts)
        
        # Draw EQ response curve
        self._draw_eq_curve(overlay_surface, waveform_rect, curve_color, theme)
        
        # Draw frequency band labels
        self._draw_frequency_labels(overlay_surface, waveform_rect, theme, fonts)
        
        # Apply overlay to screen
        screen.blit(overlay_surface, waveform_rect.topleft)
    
    def _draw_frequency_grid(self, surface: pygame.Surface, rect: pygame.Rect, color: Tuple[int, int, int, int], fonts: Dict[str, pygame.font.Font]):
        """Draw frequency grid lines"""
        # Major frequency lines (1kHz, 10kHz)
        major_frequencies = [100, 1000, 10000]
        
        for freq in major_frequencies:
            # Calculate x position (logarithmic scale)
            x_ratio = (np.log10(freq) - np.log10(20)) / (np.log10(20000) - np.log10(20))
            x = int(x_ratio * rect.width)
            
            if 0 <= x <= rect.width:
                # Draw vertical line
                pygame.draw.line(surface, color, (x, 0), (x, rect.height), 1)
    
    def _draw_eq_curve(self, surface: pygame.Surface, rect: pygame.Rect, color: Tuple[int, int, int], theme):
        """Draw the main EQ response curve"""
        if len(self.current_curve) < 2:
            return
        
        # Calculate curve points
        points = []
        center_y = rect.height // 2
        
        for i, gain in enumerate(self.current_curve):
            x = int((i / (len(self.current_curve) - 1)) * rect.width)
            # Scale gain (-20dB to +20dB) to pixel height
            gain_ratio = gain / 20.0  # Normalize to -1 to +1
            y_offset = int(gain_ratio * rect.height * 0.3)  # 30% of height for max gain
            y = center_y - y_offset
            
            # Clamp y to surface bounds
            y = max(0, min(rect.height - 1, y))
            points.append((x, y))
        
        # Draw the curve with glow effect
        if len(points) >= 2:
            # Draw glow effect
            for glow_layer in range(3, 0, -1):
                glow_color = (*color[:3], 80 // glow_layer)
                glow_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                
                if len(points) >= 2:
                    pygame.draw.lines(glow_surface, glow_color, False, points, 
                                    self.curve_thickness + glow_layer * 2)
                surface.blit(glow_surface, (0, 0))
            
            # Draw main curve
            pygame.draw.lines(surface, color, False, points, self.curve_thickness)
            
            # Draw center line (0dB reference)
            center_line_color = (*theme.TEXT_SECONDARY[:3], 100)
            pygame.draw.line(surface, center_line_color, (0, center_y), (rect.width, center_y), 1)
    
    def _draw_frequency_labels(self, surface: pygame.Surface, rect: pygame.Rect, theme, fonts: Dict[str, pygame.font.Font]):
        """Draw frequency band labels"""
        labels = [
            (100, "100Hz"),
            (1000, "1kHz"),
            (10000, "10kHz")
        ]
        
        for freq, label in labels:
            # Calculate x position
            x_ratio = (np.log10(freq) - np.log10(20)) / (np.log10(20000) - np.log10(20))
            x = int(x_ratio * rect.width)
            
            if 0 <= x <= rect.width - 50:  # Leave space for text
                # Create label
                try:
                    label_surface = theme.create_neon_text(fonts['tiny'], label, theme.TEXT_SECONDARY, 1)
                    label_rect = label_surface.get_rect(center=(x, rect.height - 10))
                    surface.blit(label_surface, label_rect)
                except:
                    pass  # Skip if font fails
    
    def toggle_overlay(self):
        """Toggle the EQ overlay visibility"""
        self.show_overlay = not self.show_overlay
    
    def set_opacity(self, opacity: float):
        """Set overlay opacity (0.0 to 1.0)"""
        self.overlay_opacity = max(0.0, min(1.0, opacity))