"""
Turntable Widget - Visual Turntable Component

Displays a visual turntable with tick marks and rotation visualization.
"""

import pygame
import math
from typing import Tuple, Dict, Any, Optional


class TurntableWidget:
    """Visual turntable component with tick marks and rotation"""
    
    def __init__(self, track_id: int, rect: pygame.Rect):
        """Initialize the turntable widget"""
        self.track_id = track_id
        self.rect = rect
        self.center = rect.center
        self.radius = min(rect.width, rect.height) // 2 - 20
        
        # State
        self.rotation = 0.0  # Current rotation angle in degrees
        self.is_spinning = False
        self.is_playing = False  # Track playback state
        self.rpm = 33.33  # Records per minute (visual rotation speed)
        self.track_bpm = 0.0  # Track's actual BPM for display
        self.mouse_dragging = False
        self.last_mouse_angle = 0.0
        self.scratch_mode = False    # True when actively scratching
        self.position_control = True  # Allow position control via turntable
        
        # Advanced beat matching controls
        self.accumulated_rotation = 0.0  # Accumulated rotation for fine control
        self.sensitivity_mode = "fine"  # "fine", "medium", "coarse" 
        self.last_position_update = 0
        self.velocity_damping = 0.95  # Smooth velocity decay
        self.current_velocity = 0.0   # Current angular velocity
        self.reverse_mode = False     # Track if spinning backwards
        
        # Continuous motion support
        self.is_continuously_moving = False
        self.target_velocity = 0.0    # Target velocity when dragging
        self.acceleration = 3.0       # Increased for faster response
        self.momentum_decay = 0.96    # Slightly faster decay for quicker stops
        self.min_velocity_threshold = 0.05  # Lower threshold for more responsive movement
        
        # Distance-based motion for natural turntable feel
        self.mouse_distance_from_center = 0
        self.max_drag_radius = 150    # Maximum effective drag distance
        
        # Visual settings
        self.tick_count = 32  # Number of tick marks
        self.tick_length = 15
        self.major_tick_interval = 4  # Every 4th tick is red/major
        
        # Play/Pause button
        button_size = 40
        self.play_button_rect = pygame.Rect(
            self.center[0] - button_size // 2,
            self.center[1] - button_size // 2,
            button_size,
            button_size
        )
        
        # Callback for play/pause events
        self.on_play_pause = None  # Will be set by parent
        self.on_position_change = None  # Will be set by parent for scratching
    
    def on_mouse_down(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button down"""
        if button == 1:  # Left click
            # Check if clicking on play/pause button
            if self.play_button_rect.collidepoint(mouse_pos):
                # Toggle play/pause
                self.is_playing = not self.is_playing
                if self.on_play_pause:
                    self.on_play_pause(self.track_id, self.is_playing)
                return
            
            # Check if clicking on turntable for dragging
            distance = math.sqrt((mouse_pos[0] - self.center[0])**2 + 
                               (mouse_pos[1] - self.center[1])**2)
            if distance <= self.radius:
                self.mouse_dragging = True
                self.last_mouse_angle = self._get_mouse_angle(mouse_pos)
    
    def on_mouse_up(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button up"""
        if button == 1:
            self.mouse_dragging = False
    
    def on_mouse_motion(self, mouse_pos: Tuple[int, int]):
        """Handle mouse motion for advanced scratching/position control with continuous movement"""
        if not self.mouse_dragging or not self.position_control:
            self.target_velocity = 0.0  # Stop target velocity when not dragging
            return
            
        # Calculate distance from center for velocity scaling
        dx = mouse_pos[0] - self.center[0]
        dy = mouse_pos[1] - self.center[1]
        self.mouse_distance_from_center = min(math.sqrt(dx*dx + dy*dy), self.max_drag_radius)
        
        current_angle = self._get_mouse_angle(mouse_pos)
        angle_diff = current_angle - self.last_mouse_angle
        
        # Normalize angle difference to handle wraparound
        if angle_diff > 180:
            angle_diff -= 360
        elif angle_diff < -180:
            angle_diff += 360
        
        # Update visual rotation
        self.rotation += angle_diff
        self.last_mouse_angle = current_angle
        
        # Calculate target velocity based on distance from center and sensitivity
        # Further from center = faster movement (like real turntables)
        distance_factor = self.mouse_distance_from_center / self.max_drag_radius
        
        # Determine direction based on mouse position relative to center
        if self.mouse_distance_from_center > 15:  # Reduced dead zone for better responsiveness
            # Calculate desired velocity based on mouse position
            if distance_factor > 0.05:  # Lowered threshold for easier triggering
                # Velocity scales with distance from center (increased for better response)
                base_velocity = distance_factor * 60  # Increased from 15 to 60 degrees per frame
                
                # Apply sensitivity scaling (affects velocity, not range)
                if self.sensitivity_mode == "fine":
                    velocity_scale = 1.0   # Full velocity for fine control but precise
                elif self.sensitivity_mode == "medium":
                    velocity_scale = 3.0   # Faster velocity for medium control
                else:  # coarse
                    velocity_scale = 5.0   # Fastest velocity for coarse navigation
                
                # Direction based on which side of turntable mouse is on
                angle_from_top = (current_angle + 90) % 360  # 0 = top, 180 = bottom
                if 0 <= angle_from_top < 180:
                    direction = 1  # Forward (right side)
                else:
                    direction = -1  # Reverse (left side)
                
                self.target_velocity = base_velocity * velocity_scale * direction
                self.reverse_mode = direction < 0
                self.is_continuously_moving = True
            else:
                self.target_velocity = 0.0
                self.is_continuously_moving = False
        else:
            self.target_velocity = 0.0
            self.is_continuously_moving = False
    
    def on_mouse_up(self, mouse_pos: Tuple[int, int], button: int):
        """Handle mouse button up - stop continuous movement"""
        if button == 1:
            self.mouse_dragging = False
            self.target_velocity = 0.0
            self.is_continuously_moving = False
            self.scratch_mode = False
    
    def update_continuous_motion(self):
        """Update continuous motion and momentum (call this every frame)"""
        # Smoothly approach target velocity
        velocity_diff = self.target_velocity - self.current_velocity
        if abs(velocity_diff) > 0.1:
            self.current_velocity += velocity_diff * self.acceleration * 0.016  # Assume 60fps
        else:
            self.current_velocity = self.target_velocity
        
        # Apply momentum decay when not actively dragging
        if not self.mouse_dragging:
            self.current_velocity *= self.momentum_decay
            if abs(self.current_velocity) < self.min_velocity_threshold:
                self.current_velocity = 0.0
                self.is_continuously_moving = False
        
        # Apply velocity to create continuous movement
        if abs(self.current_velocity) > 0.01:
            self.scratch_mode = True
            self.reverse_mode = self.current_velocity < 0
            
            # Convert velocity to time delta for position updates
            # All modes now have same base sensitivity for full range
            # Precision is controlled by velocity scaling, not sensitivity factors
            sensitivity_factors = {
                "fine": 0.1,      # Same as coarse for full range
                "medium": 0.1,    # Same as coarse for full range  
                "coarse": 0.1     # Full range navigation
            }
            sensitivity_factor = sensitivity_factors.get(self.sensitivity_mode, 0.1)
            
            # Calculate time delta based on current velocity (full range for all modes)
            rotation_cycles = self.current_velocity / 360.0
            time_delta = rotation_cycles * sensitivity_factor * 10  # Full range scaling
            
            # Send position update for continuous movement
            if self.on_position_change and abs(time_delta) > 0.0001:  # Lowered threshold for better responsiveness
                self.on_position_change(self.track_id, time_delta)
        else:
            self.scratch_mode = False
    
    def _get_mouse_angle(self, mouse_pos: Tuple[int, int]) -> float:
        """Get angle of mouse position relative to turntable center"""
        dx = mouse_pos[0] - self.center[0]
        dy = mouse_pos[1] - self.center[1]
        return math.degrees(math.atan2(dy, dx))
    
    def update(self, is_playing: bool, bpm: float):
        """Update turntable state and continuous motion"""
        self.is_spinning = is_playing
        self.track_bpm = bpm  # Store the actual track BPM
        
        # Update continuous motion from user interaction
        self.update_continuous_motion()
        
        # Normal playback rotation (when track is playing and not being scratched)
        if is_playing and not self.mouse_dragging and not self.is_continuously_moving:
            # Calculate rotation speed based on BPM
            # Assume 4/4 time signature
            beats_per_second = bpm / 60.0
            rotations_per_second = beats_per_second / 4.0  # One rotation per 4 beats
            self.rotation += rotations_per_second * (360.0 / 60.0)  # Convert to degrees per frame
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the turntable widget"""
        # Draw outer ring
        pygame.draw.circle(screen, theme['border'], self.center, self.radius, 3)
        
        # Draw inner disc
        inner_radius = self.radius - 30
        pygame.draw.circle(screen, theme['panel'], self.center, inner_radius)
        pygame.draw.circle(screen, theme['border'], self.center, inner_radius, 2)
        
        # Draw tick marks
        self._draw_tick_marks(screen, theme)
        
        # Draw play/pause button
        self._draw_play_pause_button(screen, theme)
        
        # Draw center dot with scratch mode feedback
        if self.scratch_mode:
            # Pulsing center dot when scratching
            pulse_size = 8 + int(abs(self.current_velocity))
            if self.reverse_mode:
                center_color = theme.get('red', (255, 0, 0))  # Red for reverse
            else:
                center_color = theme.get('green', (0, 255, 0))  # Green for forward
        else:
            pulse_size = 8
            center_color = theme['accent']
        pygame.draw.circle(screen, center_color, self.center, pulse_size)
        
        # Draw sensitivity mode indicator
        mode_colors = {
            'fine': theme.get('blue', (0, 100, 255)),
            'medium': theme.get('yellow', (255, 255, 0)), 
            'coarse': theme.get('red', (255, 100, 0))
        }
        mode_color = mode_colors.get(self.sensitivity_mode, theme['accent'])
        
        # Small ring around center to show sensitivity
        pygame.draw.circle(screen, mode_color, self.center, 15, 2)
        
        # Draw track label with auto neon text
        label_surface = theme.create_auto_neon_text(fonts['medium'], f"TRACK {self.track_id}", theme.TEXT_ACCENT)
        label_rect = label_surface.get_rect(center=(self.center[0], self.rect.bottom - 40))
        screen.blit(label_surface, label_rect)
        
        # Draw sensitivity mode label
        mode_text = f"MODE: {self.sensitivity_mode.upper()}"
        mode_surface = theme.create_auto_neon_text(fonts['tiny'], mode_text, mode_color)
        mode_rect = mode_surface.get_rect(center=(self.center[0], self.rect.bottom - 25))
        screen.blit(mode_surface, mode_rect)
        
        # Draw velocity indicator when scratching
        if self.scratch_mode and abs(self.current_velocity) > 1:
            velocity_text = f"{'←' if self.reverse_mode else '→'} {abs(self.current_velocity):.1f}°/f"
            vel_surface = theme.create_auto_neon_text(fonts['tiny'], velocity_text, center_color)
            vel_rect = vel_surface.get_rect(center=(self.center[0], self.rect.bottom - 10))
            screen.blit(vel_surface, vel_rect)
        screen.blit(label_surface, label_rect)
        
        # Draw track info and BPM
        if self.track_bpm > 0:
            # Draw large BPM display above the turntable
            bpm_bg_rect = pygame.Rect(self.center[0] - 40, self.rect.y - 45, 80, 30)
            pygame.draw.rect(screen, theme.PANEL_BG, bpm_bg_rect)
            pygame.draw.rect(screen, theme.NEON_GREEN, bpm_bg_rect, 2)
            
            # Large BPM text with auto neon effect
            bpm_surface = theme.create_auto_neon_text(fonts['medium'], f"{self.track_bpm:.1f}", theme.NEON_GREEN)
            bpm_rect = bpm_surface.get_rect(center=(self.center[0], self.rect.y - 30))
            screen.blit(bpm_surface, bpm_rect)
            
            # BPM label with auto neon
            label_surface = theme.create_auto_neon_text(fonts['tiny'], "BPM", theme.TEXT_ACCENT)
            label_rect = label_surface.get_rect(center=(self.center[0], self.rect.y - 15))
            screen.blit(label_surface, label_rect)
    
    def _draw_tick_marks(self, screen: pygame.Surface, theme):
        """Draw tick marks around the turntable"""
        for i in range(self.tick_count):
            angle = (i * 360 / self.tick_count) + self.rotation
            angle_rad = math.radians(angle)
            
            # Calculate tick mark positions
            outer_x = self.center[0] + (self.radius - 5) * math.cos(angle_rad)
            outer_y = self.center[1] + (self.radius - 5) * math.sin(angle_rad)
            
            # Major tick marks (every 4th) are longer and red
            if i % self.major_tick_interval == 0:
                inner_x = self.center[0] + (self.radius - self.tick_length - 5) * math.cos(angle_rad)
                inner_y = self.center[1] + (self.radius - self.tick_length - 5) * math.sin(angle_rad)
                color = theme['red']
                width = 3
            else:
                inner_x = self.center[0] + (self.radius - self.tick_length // 2 - 5) * math.cos(angle_rad)
                inner_y = self.center[1] + (self.radius - self.tick_length // 2 - 5) * math.sin(angle_rad)
                color = theme['text']
                width = 1
            
            pygame.draw.line(screen, color, (outer_x, outer_y), (inner_x, inner_y), width)
    
    def _draw_play_pause_button(self, screen: pygame.Surface, theme):
        """Draw the central play/pause button"""
        button_center = self.play_button_rect.center
        button_radius = self.play_button_rect.width // 2
        
        # Draw button background
        if self.is_playing:
            button_color = theme.get('green', (0, 255, 0))
        else:
            button_color = theme.get('red', (255, 0, 0))
        
        pygame.draw.circle(screen, button_color, button_center, button_radius)
        pygame.draw.circle(screen, theme['border'], button_center, button_radius, 2)
        
        # Draw play or pause symbol
        if self.is_playing:
            # Draw pause symbol (two vertical bars)
            bar_width = 4
            bar_height = 16
            bar_spacing = 6
            
            left_bar_x = button_center[0] - bar_spacing // 2 - bar_width
            right_bar_x = button_center[0] + bar_spacing // 2
            bar_y = button_center[1] - bar_height // 2
            
            pygame.draw.rect(screen, (255, 255, 255), 
                           (left_bar_x, bar_y, bar_width, bar_height))
            pygame.draw.rect(screen, (255, 255, 255), 
                           (right_bar_x, bar_y, bar_width, bar_height))
        else:
            # Draw play symbol (triangle pointing right)
            triangle_size = 12
            triangle_points = [
                (button_center[0] - triangle_size // 2 + 2, button_center[1] - triangle_size // 2),
                (button_center[0] - triangle_size // 2 + 2, button_center[1] + triangle_size // 2),
                (button_center[0] + triangle_size // 2 + 2, button_center[1])
            ]
            pygame.draw.polygon(screen, (255, 255, 255), triangle_points)
    
    def update_layout(self, new_rect: pygame.Rect):
        """Update component layout when dragged/resized"""
        # Update main rect
        self.rect = new_rect
        
        # Recalculate center based on new rect
        self.center = (new_rect.centerx, new_rect.centery)
        
        # Update radius to fit new size
        self.radius = min(new_rect.width, new_rect.height) // 2 - 20
        
        # Update play/pause button position
        button_size = 40
        self.play_button_rect = pygame.Rect(
            self.center[0] - button_size // 2,
            self.center[1] - button_size // 2,
            button_size,
            button_size
        )
        
        print(f"Turntable {self.track_id} moved - center: {self.center}, radius: {self.radius}")
