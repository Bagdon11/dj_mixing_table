"""
Beat Countdown Timer - Metronome Synchronized Countdown

Visual countdown timer that syncs directly to the beat grid and metronome,
showing time remaining until the next beat for precise beat matching.
"""

import pygame
import math
import time
from typing import Optional, Tuple


class BeatCountdownTimer:
    """Beat countdown timer synchronized to metronome/beat grid"""
    
    def __init__(self, track_id: int, rect: pygame.Rect):
        """Initialize the beat countdown timer"""
        self.track_id = track_id
        self.rect = rect
        self.center = rect.center
        
        # Beat sync properties
        self.current_bpm = 120.0
        self.beat_offset = 0.0  # Offset from beat grid
        self.beats_per_bar = 4
        self.time_per_beat = 60.0 / self.current_bpm  # Time per beat in seconds
        
        # Visual properties
        self.font_size = 36
        self.small_font_size = 18
        self.font = pygame.font.Font(None, self.font_size)
        self.small_font = pygame.font.Font(None, self.small_font_size)
        
        # Colors (cyberpunk theme)
        self.bg_color = (10, 10, 15)
        self.border_color = (0, 255, 200)
        self.countdown_color = (255, 100, 255)  # Bright magenta for countdown
        self.beat_color = (0, 255, 100)        # Green for beat indicator
        self.bar_color = (255, 200, 0)         # Gold for bar indicator
        
        # Animation properties
        self.flash_intensity = 0.0
        self.beat_flash_duration = 0.2  # Flash duration in seconds
        self.last_beat_time = 0.0
        
        # State tracking
        self.is_synced = False
        self.waveform_ref = None  # Reference to associated waveform for sync
        self.opposite_waveform_ref = None  # Reference to opposite track's waveform for cross-sync
        self.sync_source = "NONE"  # Track which source we're syncing to
        
    def connect_to_waveform(self, waveform):
        """Connect to a waveform for beat synchronization"""
        self.waveform_ref = waveform
        
    def connect_to_opposite_waveform(self, opposite_waveform):
        """Connect to opposite track's waveform for cross-track synchronization"""
        self.opposite_waveform_ref = opposite_waveform
        
    def update_beat_sync(self, current_time: float):
        """Update beat synchronization from connected waveform or opposite track"""
        # Determine which waveform to sync to based on playing state
        sync_waveform = None
        sync_source = "NONE"
        
        # Check if our own track is playing and has beat data
        if (self.waveform_ref and 
            hasattr(self.waveform_ref, 'connected_track') and 
            self.waveform_ref.connected_track and 
            getattr(self.waveform_ref.connected_track, 'is_playing', False)):
            
            # Our track is playing, sync to our own beat grid
            sync_waveform = self.waveform_ref
            sync_source = f"TRACK {self.track_id}"
        elif (self.opposite_waveform_ref and 
              hasattr(self.opposite_waveform_ref, 'connected_track') and 
              self.opposite_waveform_ref.connected_track and 
              getattr(self.opposite_waveform_ref.connected_track, 'is_playing', False)):
            
            # Opposite track is playing, sync to opposite beat grid for beat matching
            sync_waveform = self.opposite_waveform_ref
            opposite_track_id = 2 if self.track_id == 1 else 1
            sync_source = f"TRACK {opposite_track_id}"
            
        if not sync_waveform:
            self.is_synced = False
            return
            
        # Get beat data from the selected waveform
        if hasattr(sync_waveform, 'current_bpm') and sync_waveform.current_bpm > 0:
            self.current_bpm = sync_waveform.current_bpm
            self.time_per_beat = 60.0 / self.current_bpm
            
        # Get beat offset if available - check multiple possible attribute names
        beat_offset_found = False
        for attr_name in ['beat_offset', 'first_beat_offset', 'beat_grid_offset']:
            if hasattr(sync_waveform, attr_name):
                offset_value = getattr(sync_waveform, attr_name)
                if offset_value is not None:
                    self.beat_offset = offset_value
                    self.is_synced = True
                    beat_offset_found = True
                    break
        
        if not beat_offset_found:
            # Try to get from beat grid if available
            if hasattr(sync_waveform, 'beat_positions') and len(sync_waveform.beat_positions) > 0:
                self.beat_offset = sync_waveform.beat_positions[0]  # First beat position
                self.is_synced = True
            else:
                self.is_synced = False
            
        # Store sync source for display
        self.sync_source = sync_source
            
        # Update flash animation
        self._update_beat_flash(current_time)
        
    def _update_beat_flash(self, current_time: float):
        """Update beat flash animation"""
        if not self.is_synced:
            self.flash_intensity = 0.0
            return
        
        # Use track playback position for accurate flash timing
        track_position = self._get_track_position()
        if track_position is None:
            track_position = current_time - self.beat_offset
            
        # Calculate time since last beat
        time_in_beat = track_position % self.time_per_beat
        
        # Check if we just hit a beat (within flash duration)
        if time_in_beat < self.beat_flash_duration:
            # Calculate which beat number we're on
            total_beats = int(track_position / self.time_per_beat)
            is_bar_beat = (total_beats % self.beats_per_bar) == 0
            
            # Flash intensity decreases over flash duration
            progress = time_in_beat / self.beat_flash_duration
            if is_bar_beat:
                self.flash_intensity = (1.0 - progress) * 1.0  # Full intensity for bar beats
            else:
                self.flash_intensity = (1.0 - progress) * 0.6  # Reduced intensity for regular beats
        else:
            self.flash_intensity = 0.0
    
    def get_countdown_info(self, current_time: float) -> Tuple[float, int, bool]:
        """Get countdown information: (time_to_next_beat, beat_number, is_bar_beat)"""
        if not self.is_synced:
            return 0.0, 0, False
        
        # Use track playback position instead of system time for accurate sync
        track_position = self._get_track_position()
        if track_position is None:
            # Fallback to system time if track position not available
            track_position = current_time - self.beat_offset
        
        # Calculate time position within current beat
        time_in_beat = track_position % self.time_per_beat
        time_to_next_beat = self.time_per_beat - time_in_beat
        
        # Calculate beat number
        total_beats = int(track_position / self.time_per_beat)
        beat_in_bar = (total_beats % self.beats_per_bar) + 1
        
        # Check if next beat is a bar beat (beat 1)
        next_beat_number = (total_beats + 1) % self.beats_per_bar + 1
        is_next_bar_beat = next_beat_number == 1
        
        return time_to_next_beat, beat_in_bar, is_next_bar_beat
    
    def _get_track_position(self) -> Optional[float]:
        """Get current track playback position in seconds"""
        # First check the waveform we're syncing to
        if (self.waveform_ref and 
            hasattr(self.waveform_ref, 'connected_track') and 
            self.waveform_ref.connected_track and 
            getattr(self.waveform_ref.connected_track, 'is_playing', False)):
            
            track = self.waveform_ref.connected_track
            if hasattr(track, 'position'):
                return track.position
        
        # Check opposite waveform for cross-track sync
        elif (self.opposite_waveform_ref and 
              hasattr(self.opposite_waveform_ref, 'connected_track') and 
              self.opposite_waveform_ref.connected_track and 
              getattr(self.opposite_waveform_ref.connected_track, 'is_playing', False)):
            
            track = self.opposite_waveform_ref.connected_track
            if hasattr(track, 'position'):
                return track.position
        
        return None
    
    def draw(self, screen: pygame.Surface, current_time: float):
        """Draw the beat countdown timer"""
        # Update beat synchronization
        self.update_beat_sync(current_time)
        
        # Get countdown info
        time_to_next, current_beat, is_next_bar = self.get_countdown_info(current_time)
        
        # Draw background with border
        pygame.draw.rect(screen, self.bg_color, self.rect, 0)
        
        # Apply beat flash to border
        flash_color = self.border_color
        if self.flash_intensity > 0:
            # Mix with beat color based on flash intensity
            r = int(self.border_color[0] * (1 - self.flash_intensity) + self.beat_color[0] * self.flash_intensity)
            g = int(self.border_color[1] * (1 - self.flash_intensity) + self.beat_color[1] * self.flash_intensity)
            b = int(self.border_color[2] * (1 - self.flash_intensity) + self.beat_color[2] * self.flash_intensity)
            flash_color = (r, g, b)
            
        border_width = max(2, int(2 + self.flash_intensity * 4))
        pygame.draw.rect(screen, flash_color, self.rect, border_width)
        
        # Use rect.center dynamically so text moves with the box in editor
        center_x, center_y = self.rect.center
        
        if not self.is_synced:
            # Display "NO SYNC" message
            text = self.font.render("NO SYNC", True, (100, 100, 100))
            text_rect = text.get_rect(center=(center_x, center_y - 10))
            screen.blit(text, text_rect)
            
            # Show which track we're waiting for
            waiting_text = f"Waiting for playback..."
            waiting_surface = self.small_font.render(waiting_text, True, (100, 100, 100))
            waiting_rect = waiting_surface.get_rect(center=(center_x, center_y + 10))
            screen.blit(waiting_surface, waiting_rect)
            return
        
        # Display countdown time
        countdown_ms = int(time_to_next * 1000) % 1000
        countdown_text = f"{countdown_ms:03d}ms"
        
        # Color countdown based on proximity to beat
        countdown_intensity = 1.0 - (time_to_next / self.time_per_beat)
        if is_next_bar:
            # Gold color for bar beats
            color_r = int(255 * countdown_intensity + 100 * (1 - countdown_intensity))
            color_g = int(200 * countdown_intensity + 50 * (1 - countdown_intensity))
            color_b = int(0 * countdown_intensity + 20 * (1 - countdown_intensity))
            countdown_color = (color_r, color_g, color_b)
        else:
            # Magenta color for regular beats
            color_r = int(255 * countdown_intensity + 100 * (1 - countdown_intensity))
            color_g = int(100 * countdown_intensity + 50 * (1 - countdown_intensity))
            color_b = int(255 * countdown_intensity + 100 * (1 - countdown_intensity))
            countdown_color = (color_r, color_g, color_b)
        
        countdown_surface = self.font.render(countdown_text, True, countdown_color)
        countdown_rect = countdown_surface.get_rect(center=(center_x, center_y - 8))
        screen.blit(countdown_surface, countdown_rect)
        
        # Display beat information with sync source
        beat_info = f"Beat {current_beat}/4"
        if current_beat == 1:
            beat_color = self.bar_color  # Highlight beat 1
        else:
            beat_color = self.beat_color
            
        beat_surface = self.small_font.render(beat_info, True, beat_color)
        beat_rect = beat_surface.get_rect(center=(center_x, center_y + 15))
        screen.blit(beat_surface, beat_rect)
        
        # Display sync source and BPM
        sync_info = f"Sync: {getattr(self, 'sync_source', 'UNKNOWN')}"
        sync_surface = self.small_font.render(sync_info, True, self.border_color)
        sync_rect = sync_surface.get_rect(center=(center_x, center_y + 30))
        screen.blit(sync_surface, sync_rect)
        
    def handle_event(self, event):
        """Handle pygame events (if needed for future interactivity)"""
        pass
    
    def set_bpm(self, bpm: float):
        """Manually set BPM (fallback when not synced to waveform)"""
        self.current_bpm = bpm
        self.time_per_beat = 60.0 / bpm
        
    def reset_sync(self):
        """Reset synchronization state"""
        self.is_synced = False
        self.beat_offset = 0.0
        self.flash_intensity = 0.0