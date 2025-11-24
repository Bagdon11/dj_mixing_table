"""
Main Window - Primary GUI Interface

This module contains the main window class that manages the overall
GUI layout and user interface components for the DJ mixing table.
"""

import pygame
import math
import os
import time
import numpy as np
from typing import Optional, Tuple, Dict, Any

from ..controllers.track_controller import TrackController
from ..utils.config_manager import ConfigManager
from ..utils.cyberpunk_theme import CyberpunkTheme
from ..utils.grid_system import GridSystem, GridLayoutManager
from ..utils.layout_editor import LayoutEditor
from ..utils.microphone_analyzer import cleanup_microphone_analyzer
from .components.turntable import TurntableWidget
from .components.waveform import WaveformWidget
from .components.eq_panel import EQPanel
from .components.hotcue_panel import HotCuePanel
from .components.one_shot_panel import OneShotPanel
from .components.effects_panel import EffectsPanel
from .components.track_browser import TrackBrowserWidget
from .components.volume_slider import VolumeSlider
from .components.crossfader import CrossfaderWidget
from .components.bpm_sync import BPMSyncPanel
from .components.manual_tempo import ManualTempoPanel
from .components.beat_countdown import BeatCountdownTimer


class MainWindow:
    """Main application window for the DJ mixing table"""
    
    def __init__(self, track_controller: TrackController, config_manager: ConfigManager):
        """Initialize the main window"""
        self.track_controller = track_controller
        self.config_manager = config_manager
        
        # Window settings
        self.width = 1600  # Increased width for track browser
        self.height = 900  # Increased height for better layout
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("DJ Mixing Table - CYBERPUNK MODE")
        
        # Cyberpunk theme
        self.theme = CyberpunkTheme()
        
        # Grid system for visual layout positioning
        self.grid_system = GridSystem(self.width, self.height, grid_size=50)
        self.grid_layout = GridLayoutManager(self.grid_system)
        
        # Display grid system info
        print(self.grid_system.get_layout_description())
        
        # Animation timing
        self.start_time = time.time()
        
        # Grid background
        self.grid_background = self.theme.create_grid_pattern(self.width, self.height)
        
        # Fonts
        pygame.font.init()
        self.fonts = {
            'tiny': pygame.font.Font(None, 14),
            'small': pygame.font.Font(None, 18),
            'medium': pygame.font.Font(None, 24),
            'large': pygame.font.Font(None, 32),
            'xlarge': pygame.font.Font(None, 48)
        }
        
        # Layout regions
        self.regions = self._calculate_layout()
        
        # Initialize layout editor
        self.layout_editor = LayoutEditor(grid_size=10)
        
        # Create GUI components
        self.turntable1 = TurntableWidget(1, self.regions['turntable1'])
        self.turntable2 = TurntableWidget(2, self.regions['turntable2'])
        
        # Beat Countdown Timers - sync to metronome/beat grid
        self.countdown1 = BeatCountdownTimer(1, self.regions['countdown1'])
        self.countdown2 = BeatCountdownTimer(2, self.regions['countdown2'])
        self.waveform1 = WaveformWidget(1, self.regions['waveform1'])
        self.waveform2 = WaveformWidget(2, self.regions['waveform2'])
        self.eq_panel1 = EQPanel(1, self.regions['eq1'])
        self.eq_panel2 = EQPanel(2, self.regions['eq2'])
        self.hotcue_panel1 = HotCuePanel(1, self.regions['hotcues1'], 
                                        hot_cue_callback=lambda: self._sync_hot_cues_to_waveform(1))
        self.hotcue_panel2 = HotCuePanel(2, self.regions['hotcues2'],
                                        hot_cue_callback=lambda: self._sync_hot_cues_to_waveform(2))
        self.volume_slider1 = VolumeSlider(1, self.regions['volume1'].x, self.regions['volume1'].y, 
                                          self.regions['volume1'].width, self.regions['volume1'].height)
        self.volume_slider2 = VolumeSlider(2, self.regions['volume2'].x, self.regions['volume2'].y,
                                          self.regions['volume2'].width, self.regions['volume2'].height)
        self.one_shot_panel = OneShotPanel(self.regions['oneshots'], 
                                           audio_callback=lambda name: self.track_controller.play_one_shot(name))
        self.track_browser = TrackBrowserWidget(self.regions['track_browser'])
        
        # Effects panels for both tracks
        self.effects_panel1 = EffectsPanel(self.regions['effects1'], track_id=1,
                                           effect_callback=self._handle_effect_change)
        self.effects_panel2 = EffectsPanel(self.regions['effects2'], track_id=2,
                                           effect_callback=self._handle_effect_change)
        
        # Link volume sliders to waveforms so they move together
        self.waveform1.volume_slider = self.volume_slider1
        self.waveform2.volume_slider = self.volume_slider2
        
        # BPM Sync Panel with callback to audio engine
        self.bpm_sync_panel = BPMSyncPanel(
            self.regions['bpm_sync'].x, self.regions['bpm_sync'].y,
            self.regions['bpm_sync'].width, self.regions['bpm_sync'].height
        )
        self.bpm_sync_panel.sync_callback = self._handle_bpm_sync
        
        # Manual Tempo Control Panel for testing BPM sync
        self.manual_tempo_panel = ManualTempoPanel(
            self.width - 320, 20, 300, 200
        )
        self.manual_tempo_panel.on_bpm_change = self._handle_manual_bpm_change
        self.manual_tempo_panel.on_sync_request = self._handle_manual_sync_request
        
        # Professional crossfader with adjustable curves
        self.crossfader = CrossfaderWidget(
            self.regions['crossfader'].x, self.regions['crossfader'].y,
            self.regions['crossfader'].width, self.regions['crossfader'].height
        )
        
        # Register components with layout editor
        self._register_components_with_editor()
        
        # Set track controller references for hot cue panels
        self.hotcue_panel1.track_controller = track_controller
        self.hotcue_panel2.track_controller = track_controller
        
        # Connect turntable play/pause callbacks
        self.turntable1.on_play_pause = self._on_turntable_play_pause
        self.turntable2.on_play_pause = self._on_turntable_play_pause
        
        # Connect turntable position control callbacks
        self.turntable1.on_position_change = self._on_turntable_position_change
        self.turntable2.on_position_change = self._on_turntable_position_change
        
        # Connect turntable vocal mute callbacks
        self.turntable1.on_vocal_mute = self._on_turntable_vocal_mute
        self.turntable2.on_vocal_mute = self._on_turntable_vocal_mute
        
        # Connect crossfader callback
        self.crossfader.on_change = self._on_crossfader_change
        
        # Drag and drop state
        self.dragging_file = False
        self.drag_target_track = None
        
        # Timing for turntable seek throttling
        self.last_seek_time = {1: 0, 2: 0}
        self.seek_throttle_ms = 30  # Reduced from 50ms for more responsive seeking
        
        # Load default one-shot samples
        self._load_default_oneshots()
        
        print("Main window initialized")
    
    def _register_components_with_editor(self):
        """Register all components with the layout editor for dragging/resizing"""
        # Register all major components
        self.layout_editor.register_component(
            "Track Browser", self.regions['track_browser'],
            min_width=200, min_height=300, max_width=400, max_height=800
        )
        self.layout_editor.register_component(
            "Turntable 1", self.regions['turntable1'],
            min_width=120, min_height=120, max_width=250, max_height=250
        )
        self.layout_editor.register_component(
            "Turntable 2", self.regions['turntable2'],
            min_width=120, min_height=120, max_width=250, max_height=250
        )
        self.layout_editor.register_component(
            "Countdown 1", self.regions['countdown1'],
            min_width=120, min_height=40, max_width=250, max_height=80
        )
        self.layout_editor.register_component(
            "Countdown 2", self.regions['countdown2'],
            min_width=120, min_height=40, max_width=250, max_height=80
        )
        self.layout_editor.register_component(
            "Countdown 1", self.regions['countdown1'],
            min_width=120, min_height=40, max_width=250, max_height=80
        )
        self.layout_editor.register_component(
            "Countdown 2", self.regions['countdown2'],
            min_width=120, min_height=40, max_width=250, max_height=80
        )
        self.layout_editor.register_component(
            "EQ Panel 1", self.regions['eq1'],
            min_width=140, min_height=250, max_width=220, max_height=450  # Increased to accommodate bass knob
        )
        self.layout_editor.register_component(
            "EQ Panel 2", self.regions['eq2'],
            min_width=140, min_height=250, max_width=220, max_height=450  # Increased to accommodate bass knob
        )
        self.layout_editor.register_component(
            "Waveform 1", self.regions['waveform1'],
            min_width=400, min_height=80, max_width=1200, max_height=400
        )
        self.layout_editor.register_component(
            "Waveform 2", self.regions['waveform2'],
            min_width=400, min_height=80, max_width=1200, max_height=400
        )
        self.layout_editor.register_component(
            "Hot Cues 1", self.regions['hotcues1'],
            min_width=160, min_height=140, max_width=220, max_height=200
        )
        self.layout_editor.register_component(
            "Hot Cues 2", self.regions['hotcues2'],
            min_width=160, min_height=140, max_width=220, max_height=200
        )
        # Volume sliders are now tied to waveforms and move automatically
        self.layout_editor.register_component(
            "One-Shot Panel", self.regions['oneshots'],
            min_width=300, min_height=40, max_width=1000, max_height=120
        )
        self.layout_editor.register_component(
            "Crossfader", self.regions['crossfader'],
            min_width=60, min_height=80, max_width=120, max_height=160
        )
        self.layout_editor.register_component(
            "BPM Sync", self.regions['bpm_sync'],
            min_width=150, min_height=100, max_width=300, max_height=150
        )
        self.layout_editor.register_component(
            "Manual Tempo", self.manual_tempo_panel.rect,
            min_width=200, min_height=150, max_width=400, max_height=250
        )
        self.layout_editor.register_component(
            "Effects Panel 1", self.regions['effects1'],
            min_width=280, min_height=150, max_width=400, max_height=250
        )
        self.layout_editor.register_component(
            "Effects Panel 2", self.regions['effects2'],
            min_width=280, min_height=150, max_width=400, max_height=250
        )
        
        # Try to load default layout preset (preset 1)
        try:
            if self.layout_editor.load_layout_preset(1):
                # Successfully loaded preset 1
                self._update_components_from_editor()
                print("Loaded default layout preset 1")
            else:
                print("No default layout preset found - using default layout")
        except Exception as e:
            print(f"Error loading default layout preset: {e} - using default layout")
    
    def _load_default_oneshots(self):
        """Load default one-shot samples from assets/sounds"""
        import os
        
        samples_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'sounds')
        
        # Map button names to sample files
        sample_mappings = {
            'Kick': 'kick.wav',
            'Snare': 'snare.wav',
            'Hi-Hat': 'hihat.wav',
            'Crash': 'kick.wav',  # Reuse kick for now
            'Clap': 'snare.wav',   # Reuse snare for now
            'Rim': 'hihat.wav',    # Reuse hihat for now
            'Tom': 'kick.wav',     # Reuse kick for now
            'Cymbal': 'hihat.wav', # Reuse hihat for now
        }
        
        for button_name, sample_file in sample_mappings.items():
            sample_path = os.path.join(samples_dir, sample_file)
            if os.path.exists(sample_path):
                self.track_controller.load_one_shot(button_name, sample_path)
                print(f"Loaded one-shot: {button_name} -> {sample_file}")
            else:
                print(f"Warning: Sample file not found: {sample_path}")
    
    def _calculate_layout(self) -> Dict[str, pygame.Rect]:
        """Calculate layout regions for different components"""
        regions = {}
        
        # Left section - Track browser (moved one more cursor width left)
        browser_width = 280
        browser_height = self.height - 40
        regions['track_browser'] = pygame.Rect(
            30, 20, browser_width, browser_height
        )
        
        # Main mixing area starts after browser (adjusted for cursor-width positioning)
        mixer_start_x = 20 + browser_width + 40  # 20px offset + 280px width + 40px gap = 340px
        mixer_width = self.width - mixer_start_x - 20
        
        # Top section - Turntables and EQ (extended EQ panels for bass knob)
        top_height = 320  # Reduced from 380 to make room for crossfader
        turntable_width = 180  # Reduced from 200
        eq_width = 180  # Increased from 160 to 180 for more spacing (user requested longer box)
        eq_height = 350  # Increased from 300 to 350 for bass knob (user requested longer box)
        gap = 10
        
        # Turntables
        regions['turntable1'] = pygame.Rect(
            mixer_start_x, 20, turntable_width, turntable_width
        )
        regions['turntable2'] = pygame.Rect(
            mixer_start_x + mixer_width - turntable_width, 20, 
            turntable_width, turntable_width
        )
        
        # Beat Countdown Timers - positioned just below each turntable
        countdown_width = turntable_width
        countdown_height = 60  # Compact height for countdown display
        countdown_gap = 100  # Increased gap to move countdown timers further below turntables
        regions['countdown1'] = pygame.Rect(
            mixer_start_x, 20 + turntable_width + countdown_gap,
            countdown_width, countdown_height
        )
        regions['countdown2'] = pygame.Rect(
            mixer_start_x + mixer_width - turntable_width, 20 + turntable_width + countdown_gap,
            countdown_width, countdown_height
        )
        
        # EQ panels - much taller for proper knob spacing
        regions['eq1'] = pygame.Rect(
            mixer_start_x + turntable_width + gap, 20,
            eq_width, eq_height
        )
        regions['eq2'] = pygame.Rect(
            mixer_start_x + mixer_width - turntable_width - eq_width - gap, 20,
            eq_width, eq_height
        )
        
        # Middle section - Waveforms (repositioned to maintain spacing with one-shots moved down)
        controls_y = 16 * 50  # Grid row 16 = 800px (one-shots moved DOWN)
        controls_height = 60
        spacing_between = 10  # Original spacing between waveforms and one-shots
        waveform_height = 420  # Increased from 280 to 420 for better beat matching visibility
        waveform_y = controls_y - waveform_height - spacing_between  # = 800 - 420 - 10 = 370
        # Position waveforms shifted right by 137px to make room for hot cues
        waveform_x = 8 * 50 + 137  # Grid column 8 = pixel 400, shifted to 537
        waveform_width = 21 * 50  # 21 columns wide = 1050px
        
        regions['waveform1'] = pygame.Rect(
            waveform_x, waveform_y, waveform_width, waveform_height // 2
        )
        regions['waveform2'] = pygame.Rect(
            waveform_x, waveform_y + waveform_height // 2, 
            waveform_width, waveform_height // 2
        )
        
        # Volume sliders (attached to the right edge of each waveform)
        slider_width = 40
        regions['volume1'] = pygame.Rect(
            waveform_x + waveform_width - slider_width, waveform_y + 10, 
            slider_width, (waveform_height // 2) - 20
        )
        regions['volume2'] = pygame.Rect(
            waveform_x + waveform_width - slider_width, waveform_y + (waveform_height // 2) + 10, 
            slider_width, (waveform_height // 2) - 20
        )
        
        # Bottom section - One-shots positioned at grid row 16 (y=800px) - moved DOWN
        regions['oneshots'] = pygame.Rect(
            487, controls_y, mixer_width - 20 - 137, controls_height  # Now at y=800px (grid row 16)
        )
        
        # Professional crossfader (positioned at intersection of cells 230,231,262,263)
        crossfader_width = 80
        crossfader_height = 120  # Smaller height to fit
        # Position at intersection point: x=350, y=400 (center of crossfader)
        intersection_x = 350  # Between grid columns 6 and 7
        intersection_y = 400  # Between grid rows 7 and 8
        crossfader_x = intersection_x - crossfader_width // 2   # = 350 - 40 = 310
        crossfader_y = intersection_y - crossfader_height // 2  # = 400 - 60 = 340
        regions['crossfader'] = pygame.Rect(
            crossfader_x,
            crossfader_y,
            crossfader_width, crossfader_height
        )
        
        # Hot Cue Panels - positioned in the space created by shifting waveforms
        hotcue_width = 180
        hotcue_height = 160
        hotcue_y = 200  # Below turntables
        regions['hotcues1'] = pygame.Rect(
            360, hotcue_y, hotcue_width, hotcue_height  # Positioned in freed space
        )
        regions['hotcues2'] = pygame.Rect(
            360, hotcue_y + 170, hotcue_width, hotcue_height  # Stacked below first panel
        )
        
        # Effects Panels - positioned below hot cue panels
        effects_width = 300
        effects_height = 180
        effects_gap = 10
        effects_x1 = 360  # Left side, below hotcues
        effects_x2 = self.width - 360 - effects_width  # Right side
        effects_y = hotcue_y + 170 + hotcue_height + effects_gap  # Below second hotcue panel
        
        regions['effects1'] = pygame.Rect(
            effects_x1, effects_y, effects_width, effects_height
        )
        regions['effects2'] = pygame.Rect(
            effects_x2, effects_y, effects_width, effects_height
        )
        
        # BPM Sync Panel - Center between crossfader and waveforms
        sync_x = crossfader_x + crossfader_width + 20
        sync_y = waveform_y - 140
        regions['bpm_sync'] = pygame.Rect(
            sync_x, sync_y, 200, 120
        )
        
        # Manual Tempo Panel - Positioned near BPM sync
        manual_tempo_x = sync_x + 220  # Next to BPM sync
        manual_tempo_y = sync_y
        regions['manual_tempo'] = pygame.Rect(
            manual_tempo_x, manual_tempo_y, 250, 180
        )
        
        return regions
    
    def _get_track_position(self, track_id: int) -> Optional[float]:
        """Get current track position in seconds"""
        if track_id in self.track_controller.audio_engine.tracks:
            track = self.track_controller.audio_engine.tracks[track_id]
            return track.position
        return None
    
    def _get_track_bpm(self, track_id: int) -> float:
        """Get track BPM"""
        if track_id in self.track_controller.audio_engine.tracks:
            track = self.track_controller.audio_engine.tracks[track_id]
            return getattr(track, 'bpm', 120.0)
        return 120.0
    
    def _update_components_from_editor(self):
        """Update component positions/sizes from layout editor"""
        component_map = {
            "Track Browser": (self.track_browser, 'track_browser'),
            "Turntable 1": (self.turntable1, 'turntable1'),
            "Turntable 2": (self.turntable2, 'turntable2'),
            "Countdown 1": (self.countdown1, 'countdown1'),
            "Countdown 2": (self.countdown2, 'countdown2'),
            "EQ Panel 1": (self.eq_panel1, 'eq1'),
            "EQ Panel 2": (self.eq_panel2, 'eq2'),
            "Waveform 1": (self.waveform1, 'waveform1'),
            "Waveform 2": (self.waveform2, 'waveform2'),
            "Hot Cues 1": (self.hotcue_panel1, 'hotcues1'),
            "Hot Cues 2": (self.hotcue_panel2, 'hotcues2'),
            # Volume sliders are now tied to waveforms and move automatically
            "One-Shot Panel": (self.one_shot_panel, 'oneshots'),
            "Crossfader": (self.crossfader, 'crossfader'),
            "BPM Sync": (self.bpm_sync_panel, 'bpm_sync'),
            "Manual Tempo": (self.manual_tempo_panel, 'manual_tempo'),
            "Effects Panel 1": (self.effects_panel1, 'effects1'),
            "Effects Panel 2": (self.effects_panel2, 'effects2')
        }
        
        for name, (component, region_key) in component_map.items():
            try:
                new_rect = self.layout_editor.get_component_rect(name)
                if new_rect and component:
                    # Update regions dict
                    self.regions[region_key] = new_rect
                    
                    # Update component rect if it has one
                    if hasattr(component, 'rect'):
                        component.rect = new_rect
                        # Notify component of position change to update internal elements
                        if hasattr(component, 'update_layout'):
                            component.update_layout(new_rect)
                    elif hasattr(component, 'x') and hasattr(component, 'y'):
                        # For components with x,y,width,height properties
                        old_x, old_y = getattr(component, 'x', 0), getattr(component, 'y', 0)
                        component.x = new_rect.x
                        component.y = new_rect.y
                        component.width = new_rect.width
                        component.height = new_rect.height
                        
                        # Notify component of position change
                        if hasattr(component, 'update_layout'):
                            component.update_layout(new_rect)
                        elif hasattr(component, '_update_positions'):
                            component._update_positions(new_rect.x - old_x, new_rect.y - old_y)
            except Exception as e:
                print(f"Error updating {name}: {e}")
    
    def handle_event(self, event: pygame.event.Event):
        """Handle pygame events"""
        # Handle layout editor events first (in edit mode)
        if self.layout_editor.edit_mode:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.layout_editor.handle_mouse_down(event.pos, event.button):
                    return  # Event consumed by editor
            elif event.type == pygame.MOUSEBUTTONUP:
                if self.layout_editor.handle_mouse_up(event.pos, event.button):
                    return  # Event consumed by editor
            elif event.type == pygame.MOUSEMOTION:
                if self.layout_editor.handle_mouse_motion(event.pos, pygame.mouse.get_pressed()):
                    self._update_components_from_editor()
                    return  # Event consumed by editor
            elif event.type == pygame.KEYDOWN:
                if self.layout_editor.handle_key_down(event.key):
                    self._update_components_from_editor()
                    return  # Event consumed by editor
        
        # Handle layout editor toggle
        if event.type == pygame.KEYDOWN and event.key == pygame.K_l:
            self.layout_editor.toggle_edit_mode()  # RE-ENABLED
            return
        
        # Handle track browser events first
        selected_track = self.track_browser.handle_event(event)
        if selected_track:
            print(f"DEBUG: Track selected from browser: {selected_track.get_display_name()}")
            # Load track into the next available deck or based on mouse position
            mouse_pos = pygame.mouse.get_pos()
            print(f"DEBUG: Mouse position: {mouse_pos}")
            if self.regions['turntable1'].collidepoint(mouse_pos) or \
               self.regions['waveform1'].collidepoint(mouse_pos):
                print("DEBUG: Loading to Track 1")
                result = self.track_controller.load_track(1, selected_track.file_path)
                if result:
                    self._update_waveform(1)
                    # Always refresh BPM organization when loading tracks
                    self.track_browser.refresh_bpm_organization()
                    print(f"Loaded '{selected_track.get_display_name()}' to Track 1")
                else:
                    print(f"Failed to load '{selected_track.get_display_name()}' to Track 1")
            elif self.regions['turntable2'].collidepoint(mouse_pos) or \
                 self.regions['waveform2'].collidepoint(mouse_pos):
                print("DEBUG: Loading to Track 2")
                result = self.track_controller.load_track(2, selected_track.file_path)
                if result:
                    self._update_waveform(2)
                    # Always refresh BPM organization when loading tracks
                    self.track_browser.refresh_bpm_organization()
                    print(f"Loaded '{selected_track.get_display_name()}' to Track 2")
                else:
                    print(f"Failed to load '{selected_track.get_display_name()}' to Track 2")
            else:
                # Default to Track 1 if clicked elsewhere
                print("DEBUG: Loading to Track 1 (default)")
                result = self.track_controller.load_track(1, selected_track.file_path)
                if result:
                    self._update_waveform(1)
                    # Always refresh BPM organization when loading tracks
                    self.track_browser.refresh_bpm_organization()
                    print(f"Loaded '{selected_track.get_display_name()}' to Track 1")
                else:
                    print(f"Failed to load '{selected_track.get_display_name()}' to Track 1")
            return
        
        # Handle manual tempo panel events
        if self.manual_tempo_panel.handle_event(event):
            return
        
        if event.type == pygame.KEYDOWN:
            self._handle_keyboard(event)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self._handle_mouse_down(event)
        elif event.type == pygame.MOUSEBUTTONUP:
            self._handle_mouse_up(event)
        elif event.type == pygame.MOUSEWHEEL:
            self._handle_mouse_wheel(event)
        elif event.type == pygame.MOUSEMOTION:
            self._handle_mouse_motion(event)
        elif event.type == pygame.DROPFILE:
            self._handle_file_drop(event)
    
    def _handle_keyboard(self, event: pygame.event.Event):
        """Handle keyboard events"""
        try:
            key_mappings = self.config_manager.get_key_mappings()
            
            if event.key == pygame.K_SPACE:
                # Toggle play/pause for both tracks
                if self.track_controller.is_playing(1):
                    self.track_controller.stop_track(1)
                else:
                    self.track_controller.play_track(1)
            
            elif event.key == pygame.K_1:
                # Load sample track for testing
                self._load_sample_track(1)
            elif event.key == pygame.K_2:
                # Load sample track for testing
                self._load_sample_track(2)
            elif event.key == pygame.K_t:
                # T: Import tracks (moved from I to avoid conflict)
                self.track_browser.import_tracks()
            elif event.key == pygame.K_r:
                # Refresh library
                self.track_browser.refresh_library()
            elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                # Zoom in waveforms (+ or =)
                self.waveform1.zoom_in()
                self.waveform2.zoom_in()
            elif event.key == pygame.K_MINUS:
                # Zoom out waveforms (-)
                self.waveform1.zoom_out()
                self.waveform2.zoom_out()
            elif event.key == pygame.K_s and pygame.key.get_pressed()[pygame.K_LCTRL]:
                # Ctrl+S: Save configuration
                if self.config_manager.save_config():
                    print("💾 Configuration saved successfully!")
                else:
                    print("❌ Failed to save configuration")
            elif event.key == pygame.K_s and pygame.key.get_pressed()[pygame.K_LCTRL] and pygame.key.get_pressed()[pygame.K_LSHIFT]:
                # Ctrl+Shift+S: Save project backup
                self._save_project_backup()
            elif event.key == pygame.K_F1:
                # F1: Show help
                self._show_help()
            elif event.key == pygame.K_0:
                # Reset zoom (0)
                self.waveform1.reset_zoom()
                self.waveform2.reset_zoom()
            elif event.key == pygame.K_v:
                # Toggle vocal mute Track 1
                muted = self.track_controller.toggle_vocal_mute(1)
                self.turntable1.set_vocal_muted(muted)
                status = "🎤 MUTED" if muted else "🎤 NORMAL"
                print(f"Track 1: {status}")
            elif event.key == pygame.K_b:
                # Toggle vocal mute Track 2
                muted = self.track_controller.toggle_vocal_mute(2)
                self.turntable2.set_vocal_muted(muted)
                status = "🎤 MUTED" if muted else "🎤 NORMAL"
                print(f"Track 2: {status}")
            elif event.key == pygame.K_m:
                # Toggle vocal mute for both tracks
                muted1 = self.track_controller.toggle_vocal_mute(1)
                muted2 = self.track_controller.toggle_vocal_mute(2)
                self.turntable1.set_vocal_muted(muted1)
                self.turntable2.set_vocal_muted(muted2)
                print(f"🎤 VOCAL MUTE ALL: {'ON' if muted1 and muted2 else 'MIXED'}")
                self.track_controller.audio_engine.toggle_voice_isolation(2)
            elif event.key == pygame.K_c:
                # Cycle through crossfader curves
                curve_types = ["linear", "smooth", "sharp", "scratch", "cut"]
                current_index = curve_types.index(self.crossfader.curve_type) if self.crossfader.curve_type in curve_types else 0
                next_index = (current_index + 1) % len(curve_types)
                self.crossfader.set_curve_type(curve_types[next_index])
                print(f"🎚️ CROSSFADER CURVE: {self.crossfader.curve_presets[curve_types[next_index]]['name']}")
            elif event.key == pygame.K_LEFT:
                # Move crossfader left
                new_position = max(0.0, self.crossfader.position - 0.1)
                self.crossfader.set_position(new_position)
            elif event.key == pygame.K_RIGHT:
                # Move crossfader right  
                new_position = min(1.0, self.crossfader.position + 0.1)
                self.crossfader.set_position(new_position)
            elif event.key == pygame.K_DOWN:
                # Center crossfader
                self.crossfader.set_position(0.5)
                print("🎚️ CROSSFADER CENTERED")
            elif event.key == pygame.K_g:
                # Toggle grid overlay - DISABLED to prevent accidental overlay
                # self.grid_system.toggle_visibility()
                print("Grid overlay toggle disabled - overlays kept OFF for clean waveform view")
            elif event.key == pygame.K_n:
                # Toggle neon text rendering mode (N key)
                from src.utils.cyberpunk_theme import CyberpunkTheme
                new_mode = CyberpunkTheme.toggle_text_render_mode()
                mode_names = {'crisp': 'CRISP & READABLE', 'glow': 'GLOWING NEON', 'holo': 'HOLOGRAPHIC'}
                print(f"💫 TEXT RENDER MODE: {mode_names.get(new_mode, new_mode.upper())}")
                print("   Press 'N' to cycle: Crisp → Glow → Holographic → Crisp")
            elif event.key == pygame.K_f:
                # Toggle frequency overlay - DISABLED
                # self.eq_panel1.toggle_overlay()
                print("Frequency overlay disabled for cleaner waveform display")
            elif event.key == pygame.K_F1:
                # Show help and controls
                self._show_help()
            elif event.key == pygame.K_F5:
                # Toggle microphone input for Track 1 (changed from F1 to avoid conflict)
                mic_active = self.waveform1.toggle_microphone_input()
                print(f"🎤 TRACK 1 MICROPHONE: {'ON' if mic_active else 'OFF'}")
            elif event.key == pygame.K_F6:
                # Toggle microphone input for Track 2 (changed from F2 to avoid conflict)
                mic_active = self.waveform2.toggle_microphone_input()
                print(f"🎤 TRACK 2 MICROPHONE: {'ON' if mic_active else 'OFF'}")
            elif event.key == pygame.K_F7:
                # Toggle microphone visualization mode for Track 1 (changed from F3)
                current_mode = self.waveform1.mic_visualization_mode
                new_mode = 'spectrum' if current_mode == 'waveform' else 'waveform'
                self.waveform1.set_microphone_visualization_mode(new_mode)
                print(f"🎤 TRACK 1 MODE: {new_mode.upper()}")
            elif event.key == pygame.K_F8:
                # Toggle microphone visualization mode for Track 2 (changed from F4)
                current_mode = self.waveform2.mic_visualization_mode
                new_mode = 'spectrum' if current_mode == 'waveform' else 'waveform'
                self.waveform2.set_microphone_visualization_mode(new_mode)
                print(f"🎤 TRACK 2 MODE: {new_mode.upper()}")
            elif event.key == pygame.K_F9:
                # Toggle live track audio visualization for Track 1 (shows actual playing music)
                live_active = self.waveform1.toggle_live_track_audio()
                print(f"🎵 TRACK 1 LIVE AUDIO: {'ON' if live_active else 'OFF'}")
            elif event.key == pygame.K_F10:
                # Toggle live track audio visualization for Track 2 (shows actual playing music)
                live_active = self.waveform2.toggle_live_track_audio()
                print(f"🎵 TRACK 2 LIVE AUDIO: {'ON' if live_active else 'OFF'}")
                print("EQ overlay toggle disabled - overlays kept OFF for clean waveform view")
            elif event.key == pygame.K_q:
                # Cycle turntable 1 sensitivity mode (Q key)
                self._cycle_turntable_sensitivity(1)
            elif event.key == pygame.K_w:
                # Cycle turntable 2 sensitivity mode (W key)  
                self._cycle_turntable_sensitivity(2)
            elif event.key == pygame.K_e:
                # Set both turntables to fine mode (for beat matching)
                self.turntable1.sensitivity_mode = "fine"
                self.turntable2.sensitivity_mode = "fine"
                print("🎛️ BOTH TURNTABLES: FINE MODE (Beat Matching)")
            elif event.key == pygame.K_d:
                # Set both turntables to medium mode (normal DJing)
                self.turntable1.sensitivity_mode = "medium"
                self.turntable2.sensitivity_mode = "medium"
                print("🎛️ BOTH TURNTABLES: MEDIUM MODE (Normal DJ)")
            elif event.key == pygame.K_x:
                # Set both turntables to coarse mode (quick navigation)
                self.turntable1.sensitivity_mode = "coarse"
                self.turntable2.sensitivity_mode = "coarse"
                print("🎛️ BOTH TURNTABLES: COARSE MODE (Quick Navigation)")
            elif event.key == pygame.K_z:
                # Pitch bend down Track 1 (for fine beat matching)
                self._pitch_bend(1, -0.1)
            elif event.key == pygame.K_a:
                # Pitch bend up Track 1 (for fine beat matching)
                self._pitch_bend(1, 0.1)
            elif event.key == pygame.K_COMMA:
                # Pitch bend down Track 2 (for fine beat matching)
                self._pitch_bend(2, -0.1)
            elif event.key == pygame.K_PERIOD:
                # Pitch bend up Track 2 (for fine beat matching)
                self._pitch_bend(2, 0.1)
            
            # Hot Cue Controls for Deck 1 (Alt + number keys)
            elif pygame.key.get_pressed()[pygame.K_LALT] or pygame.key.get_pressed()[pygame.K_RALT]:
                if self.hotcue_panel1.handle_key_down(event.key):
                    pass  # Hot cue handled
                    
            # Hot Cue Controls for Deck 2 (Ctrl + number keys) 
            elif pygame.key.get_pressed()[pygame.K_LCTRL] and not pygame.key.get_pressed()[pygame.K_LSHIFT]:
                # Check if it's a hot cue key first
                if self.hotcue_panel2.handle_key_down(event.key):
                    pass  # Hot cue handled
                    
            # Loop Controls for both decks
            elif event.key == pygame.K_q:
                # Q: Loop In for Deck 1
                current_pos = self._get_track_position(1)
                if current_pos is not None:
                    self.hotcue_panel1.loop_controls.set_loop_in(current_pos)
            elif event.key == pygame.K_w:
                # W: Loop Out for Deck 1
                current_pos = self._get_track_position(1)
                if current_pos is not None:
                    self.hotcue_panel1.loop_controls.set_loop_out(current_pos)
            elif event.key == pygame.K_e:
                # E: Auto Loop for Deck 1
                current_pos = self._get_track_position(1)
                bpm = self._get_track_bpm(1)
                if current_pos is not None and bpm > 0:
                    self.hotcue_panel1.loop_controls.toggle_auto_loop(current_pos, bpm)
            elif event.key == pygame.K_u:
                # U: Loop In for Deck 2
                current_pos = self._get_track_position(2)
                if current_pos is not None:
                    self.hotcue_panel2.loop_controls.set_loop_in(current_pos)
            elif event.key == pygame.K_i:
                # I: Loop Out for Deck 1 (was import tracks - moved to T)
                current_pos = self._get_track_position(1)
                if current_pos is not None:
                    self.hotcue_panel1.loop_controls.set_loop_out(current_pos)
            elif event.key == pygame.K_o:
                # O: Loop Out for Deck 2
                current_pos = self._get_track_position(2)
                if current_pos is not None:
                    self.hotcue_panel2.loop_controls.set_loop_out(current_pos)
            elif event.key == pygame.K_p:
                # P: Auto Loop for Deck 2
                current_pos = self._get_track_position(2)
                bpm = self._get_track_bpm(2)
                if current_pos is not None and bpm > 0:
                    self.hotcue_panel2.loop_controls.toggle_auto_loop(current_pos, bpm)
            elif event.key == pygame.K_f:
                # F: Toggle EQ Frequency Visualization Overlay - DISABLED
                # if hasattr(self, 'waveform1') and hasattr(self.waveform1, 'toggle_eq_overlay'):
                #     self.waveform1.toggle_eq_overlay()
                # if hasattr(self, 'waveform2') and hasattr(self.waveform2, 'toggle_eq_overlay'):
                #     self.waveform2.toggle_eq_overlay()
                print("EQ overlay toggle disabled - overlays kept OFF for clean waveform view")
            
            # Custom key mappings
            for action, key_code in key_mappings.items():
                if event.key == key_code:
                    self._execute_keyboard_action(action)
                    
        except Exception as e:
            print(f"Error in keyboard handling: {e}")
            import traceback
            traceback.print_exc()
    
    def _cycle_turntable_sensitivity(self, track_id: int):
        """Cycle through turntable sensitivity modes"""
        try:
            turntable = self.turntable1 if track_id == 1 else self.turntable2
            modes = ["fine", "medium", "coarse"]
            current_index = modes.index(turntable.sensitivity_mode)
            new_index = (current_index + 1) % len(modes)
            new_mode = modes[new_index]
            turntable.sensitivity_mode = new_mode
            
            mode_descriptions = {
                "fine": "FINE (Beat Matching)",
                "medium": "MEDIUM (Normal DJ)", 
                "coarse": "COARSE (Quick Navigation)"
            }
            print(f"🎛️ TURNTABLE {track_id}: {mode_descriptions[new_mode]}")
        except Exception as e:
            print(f"Error cycling turntable sensitivity: {e}")
    
    def _pitch_bend(self, track_id: int, bend_amount: float):
        """Apply temporary pitch bend for beat matching"""
        try:
            if track_id in self.track_controller.audio_engine.tracks:
                track = self.track_controller.audio_engine.tracks[track_id]
                if track.is_loaded and track.custom_player:
                    # Get current speed
                    current_speed = track.custom_player.get_speed()
                    
                    # Apply small pitch bend (temporary speed adjustment)
                    new_speed = max(0.5, min(2.0, current_speed + bend_amount))
                    track.custom_player.set_speed(new_speed)
                    
                    direction = "↗" if bend_amount > 0 else "↘"
                    print(f"🎵 T{track_id}: {direction} Pitch Bend {new_speed:.2f}x")
        except Exception as e:
            print(f"Error applying pitch bend: {e}")
            
    def _handle_mouse_down(self, event: pygame.event.Event):
        """Handle mouse button down events"""
        mouse_pos = pygame.mouse.get_pos()
        
        # Check turntable interactions
        if self.regions['turntable1'].collidepoint(mouse_pos):
            self.turntable1.on_mouse_down(mouse_pos, event.button)
        elif self.regions['turntable2'].collidepoint(mouse_pos):
            self.turntable2.on_mouse_down(mouse_pos, event.button)
        
        # Check EQ panel interactions
        elif self.regions['eq1'].collidepoint(mouse_pos):
            self.eq_panel1.on_mouse_down(mouse_pos, event.button)
        elif self.regions['eq2'].collidepoint(mouse_pos):
            self.eq_panel2.on_mouse_down(mouse_pos, event.button)
        
        # Check hot cue panel interactions
        elif self.regions['hotcues1'].collidepoint(mouse_pos):
            self.hotcue_panel1.handle_mouse_down(mouse_pos, event.button)
        elif self.regions['hotcues2'].collidepoint(mouse_pos):
            self.hotcue_panel2.handle_mouse_down(mouse_pos, event.button)
        
        # Check waveform interactions (including volume sliders)
        elif self.regions['waveform1'].collidepoint(mouse_pos):
            if not self.waveform1.handle_mouse_down(mouse_pos, event.button):
                # If waveform didn't handle it, check for other waveform interactions
                pass
        elif self.regions['waveform2'].collidepoint(mouse_pos):
            if not self.waveform2.handle_mouse_down(mouse_pos, event.button):
                # If waveform didn't handle it, check for other waveform interactions
                pass
        
        # Check crossfader interactions
        elif self.regions['crossfader'].collidepoint(mouse_pos):
            self.crossfader.on_mouse_down(mouse_pos, event.button)
        
        # Check one-shot panel
        elif self.regions['oneshots'].collidepoint(mouse_pos):
            self.one_shot_panel.on_mouse_down(mouse_pos, event.button)
        
        # Check effects panels
        elif self.regions['effects1'].collidepoint(mouse_pos):
            print(f"Effects1 clicked at {mouse_pos}")
            self.effects_panel1.on_mouse_down(mouse_pos, event.button)
        elif self.regions['effects2'].collidepoint(mouse_pos):
            print(f"Effects2 clicked at {mouse_pos}")
            self.effects_panel2.on_mouse_down(mouse_pos, event.button)
        
        # Check BPM sync panel
        elif self.regions['bpm_sync'].collidepoint(mouse_pos):
            self.bpm_sync_panel.handle_mouse_down(mouse_pos, event.button)
        
        # Check crossfader
        elif self.regions['crossfader'].collidepoint(mouse_pos):
            self._handle_crossfader_interaction(mouse_pos)
    
    def _handle_mouse_wheel(self, event: pygame.event.Event):
        """Handle mouse wheel events for waveform zooming"""
        mouse_pos = pygame.mouse.get_pos()
        
        # Check if mouse is over waveforms and handle zooming
        if self.waveform1.handle_mouse_wheel(mouse_pos, event.y):
            return
        elif self.waveform2.handle_mouse_wheel(mouse_pos, event.y):
            return
    
    def _handle_mouse_up(self, event: pygame.event.Event):
        """Handle mouse button up events"""
        mouse_pos = pygame.mouse.get_pos()
        
        # Release interactions
        self.turntable1.on_mouse_up(mouse_pos, event.button)
        self.turntable2.on_mouse_up(mouse_pos, event.button)
        self.eq_panel1.on_mouse_up(mouse_pos, event.button)
        self.eq_panel2.on_mouse_up(mouse_pos, event.button)
        self.hotcue_panel1.handle_mouse_up(mouse_pos, event.button)
        self.hotcue_panel2.handle_mouse_up(mouse_pos, event.button)
        # Handle volume sliders through waveforms
        self.waveform1.handle_mouse_up(mouse_pos, event.button)
        self.waveform2.handle_mouse_up(mouse_pos, event.button)
        self.crossfader.on_mouse_up(mouse_pos, event.button)
        self.one_shot_panel.on_mouse_up(mouse_pos, event.button)
        self.effects_panel1.on_mouse_up(mouse_pos, event.button)
        self.effects_panel2.on_mouse_up(mouse_pos, event.button)
        self.bpm_sync_panel.handle_mouse_up(mouse_pos, event.button)
    
    def _handle_mouse_motion(self, event: pygame.event.Event):
        """Handle mouse motion events"""
        mouse_pos = pygame.mouse.get_pos()
        
        # Update component hover states
        self.turntable1.on_mouse_motion(mouse_pos)
        self.turntable2.on_mouse_motion(mouse_pos)
        
        # Update EQ panels and sync with audio engine
        self.eq_panel1.on_mouse_motion(mouse_pos)
        self.eq_panel2.on_mouse_motion(mouse_pos)
        
        # Update hot cue panels
        self.hotcue_panel1.handle_mouse_motion(mouse_pos)
        self.hotcue_panel2.handle_mouse_motion(mouse_pos)
        
        # Update effects panels
        self.effects_panel1.on_mouse_motion(mouse_pos, pygame.mouse.get_pressed())
        self.effects_panel2.on_mouse_motion(mouse_pos, pygame.mouse.get_pressed())
        
        # Update waveforms and volume sliders (volume sliders are handled by waveforms)
        waveform1_dragging = self.waveform1.handle_mouse_motion(mouse_pos)
        waveform2_dragging = self.waveform2.handle_mouse_motion(mouse_pos)
        
        # Update crossfader
        self.crossfader.on_mouse_motion(mouse_pos, event.rel)
        
        # Update audio engine EQ settings when knobs are being dragged
        if self.eq_panel1.active_knob and self.eq_panel1.active_knob.is_dragging:
            knob_name = self.eq_panel1.active_knob.name.lower()
            knob_value = self.eq_panel1.active_knob.value * 20.0  # Convert -1 to 1 to -20 to 20 dB
            self.track_controller.audio_engine.set_eq(1, knob_name, knob_value)
            # Update waveform EQ visualization
            self.waveform1.set_eq_band(knob_name, knob_value)
            
        if self.eq_panel2.active_knob and self.eq_panel2.active_knob.is_dragging:
            knob_name = self.eq_panel2.active_knob.name.lower()
            knob_value = self.eq_panel2.active_knob.value * 20.0  # Convert -1 to 1 to -20 to 20 dB
            self.track_controller.audio_engine.set_eq(2, knob_name, knob_value)
            # Update waveform EQ visualization
            self.waveform2.set_eq_band(knob_name, knob_value)
        
        # Update audio engine volume when sliders are being dragged
        if hasattr(self.waveform1, 'volume_slider') and self.waveform1.volume_slider and self.waveform1.volume_slider.is_dragging:
            self.track_controller.audio_engine.set_volume(1, self.waveform1.volume_slider.value)
            
        if hasattr(self.waveform2, 'volume_slider') and self.waveform2.volume_slider and self.waveform2.volume_slider.is_dragging:
            self.track_controller.audio_engine.set_volume(2, self.waveform2.volume_slider.value)
        
        self.one_shot_panel.on_mouse_motion(mouse_pos)
    
    def _handle_file_drop(self, event: pygame.event.Event):
        """Handle file drag and drop"""
        file_path = event.file
        mouse_pos = pygame.mouse.get_pos()
        
        # Add file to track library first
        if self.track_browser.add_track_file(file_path):
            print(f"Added '{os.path.basename(file_path)}' to library")
        
        # Determine target track based on drop location
        if self.regions['turntable1'].collidepoint(mouse_pos) or \
           self.regions['waveform1'].collidepoint(mouse_pos):
            result = self.track_controller.load_track(1, file_path)
            if result:
                self._update_waveform(1)
                print(f"Loaded to Track 1")
        elif self.regions['turntable2'].collidepoint(mouse_pos) or \
             self.regions['waveform2'].collidepoint(mouse_pos):
            result = self.track_controller.load_track(2, file_path)
            if result:
                self._update_waveform(2)
                print(f"Loaded to Track 2")
        else:
            # Just add to library if dropped elsewhere
            print(f"Added to library only")
    
    def _handle_crossfader_interaction(self, mouse_pos: Tuple[int, int]):
        """Handle crossfader slider interaction"""
        crossfader_rect = self.regions['crossfader']
        relative_x = mouse_pos[0] - crossfader_rect.x
        position = (relative_x / crossfader_rect.width) * 2.0 - 1.0
        position = max(-1.0, min(1.0, position))
        
        self.track_controller.set_crossfader(position)
    
    def _load_sample_track(self, track_id: int):
        """Load a sample track for testing (placeholder)"""
        try:
            # Load test audio files we created
            if track_id == 1:
                sample_path = "assets/sounds/test_tone.wav"
            else:
                sample_path = "assets/sounds/test_tone2.wav"
                
            if os.path.exists(sample_path):
                result = self.track_controller.load_track(track_id, sample_path)
                if result:
                    print(f"Successfully loaded {sample_path} into Track {track_id}")
                    self._update_waveform(track_id)
                else:
                    print(f"Failed to load {sample_path} into Track {track_id}")
            else:
                print(f"Sample track not found: {sample_path}")
                # Try other test files
                alt_files = [
                    "assets/sounds/test_track_120bpm.wav",
                    "assets/sounds/kick.wav",
                    "assets/sounds/snare.wav"
                ]
                for alt_file in alt_files:
                    if os.path.exists(alt_file):
                        result = self.track_controller.load_track(track_id, alt_file)
                        if result:
                            print(f"Loaded alternative file {alt_file} into Track {track_id}")
                            self._update_waveform(track_id)
                            break
                else:
                    print("No test tracks found")
        except Exception as e:
            print(f"Error loading sample track: {e}")
            import traceback
            traceback.print_exc()
    
    def _update_waveform(self, track_id: int):
        """Update advanced waveform display after track is loaded"""
        try:
            waveform_data = self.track_controller.audio_engine.get_track_waveform(track_id)
            track = self.track_controller.audio_engine.tracks.get(track_id)
            
            if waveform_data is not None and len(waveform_data) > 0 and track:
                if track_id == 1:
                    # Set waveform data with sample rate for spectrum analysis
                    self.waveform1.set_waveform_data(waveform_data, sample_rate=44100)
                    self.waveform1.set_track_info(track.bpm, track.duration)
                    
                    # Connect waveform to track for live audio visualization and metronome sync
                    self.waveform1.connect_to_track(track)
                    self.waveform1.connect_to_track_for_sync(track)
                    
                    # Connect countdown timer to waveform for beat synchronization
                    self.countdown1.connect_to_waveform(self.waveform1)
                    # Connect to opposite track for cross-track beat matching
                    self.countdown1.connect_to_opposite_waveform(self.waveform2)
                    print("🎵 Countdown Timer 1: Connected for metronome sync")
                    
                    # Sync hot cues from hot cue panel
                    self._sync_hot_cues_to_waveform(1)
                    
                    # Update BPM sync panel
                    self.bpm_sync_panel.set_track_bpm(1, track.bpm, is_original=True)
                    
                elif track_id == 2:
                    # Set waveform data with sample rate for spectrum analysis
                    self.waveform2.set_waveform_data(waveform_data, sample_rate=44100)
                    self.waveform2.set_track_info(track.bpm, track.duration)
                    
                    # Connect waveform to track for live audio visualization and metronome sync
                    self.waveform2.connect_to_track(track)
                    self.waveform2.connect_to_track_for_sync(track)
                    
                    # Connect countdown timer to waveform for beat synchronization
                    self.countdown2.connect_to_waveform(self.waveform2)
                    # Connect to opposite track for cross-track beat matching
                    self.countdown2.connect_to_opposite_waveform(self.waveform1)
                    print("🎵 Countdown Timer 2: Connected for metronome sync")
                    
                    # Sync hot cues from hot cue panel
                    self._sync_hot_cues_to_waveform(2)
                    
                    # Update BPM sync panel
                    self.bpm_sync_panel.set_track_bpm(2, track.bpm, is_original=True)
                    
                print(f"Updated advanced waveform for Track {track_id} with {len(waveform_data)} samples, BPM: {track.bpm:.1f}")
            else:
                print(f"No waveform data available for Track {track_id}")
        except Exception as e:
            print(f"Error updating waveform for Track {track_id}: {e}")
            import traceback
            traceback.print_exc()
    
    def _sync_hot_cues_to_waveform(self, track_id: int):
        """Sync hot cue positions from hot cue panel to waveform display"""
        try:
            # Get the appropriate hot cue panel and waveform
            if track_id == 1:
                hot_cue_panel = self.hotcue_panel1
                waveform = self.waveform1
            else:
                hot_cue_panel = self.hotcue_panel2
                waveform = self.waveform2
            
            # Get track duration for position conversion
            track = self.track_controller.audio_engine.tracks.get(track_id)
            if not track or track.duration <= 0:
                return
            
            # Clear existing hot cues in waveform
            waveform.hot_cues.clear()
            
            # Add hot cues that are set
            for i, hot_cue in enumerate(hot_cue_panel.hot_cues):
                if hot_cue.is_set and hot_cue.position is not None:
                    # Convert from seconds to normalized position (0.0 to 1.0)
                    normalized_position = hot_cue.position / track.duration
                    waveform.add_hot_cue(i, normalized_position)
            
            print(f"Synced {len([cue for cue in hot_cue_panel.hot_cues if cue.is_set])} hot cues to waveform for Track {track_id}")
            
        except Exception as e:
            print(f"Error syncing hot cues to waveform for Track {track_id}: {e}")
    
    def _handle_bpm_sync(self, track_id: int, target_bpm: float):
        """Handle BPM synchronization from sync panel"""
        try:
            success = self.track_controller.audio_engine.sync_track_to_bpm(track_id, target_bpm)
            if success:
                # Update sync panel with new BPMs
                track = self.track_controller.audio_engine.tracks[track_id]
                self.bpm_sync_panel.set_track_bpm(track_id, track.bpm)
                print(f"Successfully synced Track {track_id} to {target_bpm:.1f} BPM")
            else:
                print(f"Failed to sync Track {track_id} to {target_bpm:.1f} BPM")
        except Exception as e:
            print(f"Error handling BPM sync for Track {track_id}: {e}")
    
    def _handle_effect_change(self, track_id: int, effect_id: str, enabled: bool, intensity: float):
        """Handle audio effect state changes from effects panel"""
        try:
            self.track_controller.audio_engine.set_effect(track_id, effect_id, enabled, intensity)
        except Exception as e:
            print(f"Error handling effect change for Track {track_id}: {e}")
    
    def _detect_beats_per_loop(self, bpm: float, file_path: str) -> int:
        """Detect appropriate beats per loop cycle based on BPM and musical style"""
        # Get filename for style detection
        filename = file_path.lower() if file_path else ""
        
        # Musical style detection based on BPM and filename
        if bpm >= 160 and bpm <= 180:
            # Drum & Bass / Jungle - typically 16 beat patterns
            if any(keyword in filename for keyword in ['dnb', 'drum', 'bass', 'jungle', 'breakbeat']):
                return 16
            # Techno/Hardcore at this BPM - often 32 beats
            elif any(keyword in filename for keyword in ['techno', 'hardcore', 'gabber']):
                return 32
            else:
                return 16  # Default for this BPM range
                
        elif bpm >= 120 and bpm <= 140:
            # House/Trance - typically 32 beats per phrase
            if any(keyword in filename for keyword in ['house', 'trance', 'progressive', 'electro']):
                return 32
            # Hip Hop/R&B - often 16 beats
            elif any(keyword in filename for keyword in ['hip', 'hop', 'rap', 'rnb', 'r&b']):
                return 16
            else:
                return 32  # Default for this BPM range
                
        elif bpm >= 90 and bpm <= 119:
            # Hip Hop/Trip Hop - typically 16 beats
            if any(keyword in filename for keyword in ['hip', 'hop', 'trip', 'downtempo']):
                return 16
            # Reggae/Dub - often 8 beats
            elif any(keyword in filename for keyword in ['reggae', 'dub', 'ska']):
                return 8
            else:
                return 16  # Default for this BPM range
                
        elif bpm >= 140 and bpm <= 159:
            # Dubstep/Trap - typically 16 beats
            if any(keyword in filename for keyword in ['dubstep', 'trap', 'bass']):
                return 16
            # Hardstyle - often 32 beats
            elif any(keyword in filename for keyword in ['hardstyle', 'hardcore']):
                return 32
            else:
                return 16  # Default for this BPM range
                
        else:
            # For unusual BPMs, use general rules
            if bpm < 90:
                return 8   # Slow tempo - shorter loops
            elif bpm > 180:
                return 32  # Very fast tempo - longer patterns
            else:
                return 16  # General default
    
    def _on_turntable_play_pause(self, track_id: int, is_playing: bool):
        """Handle play/pause button press from turntables"""
        try:
            track = self.track_controller.audio_engine.tracks.get(track_id)
            if track:
                current_state = "playing" if track.is_playing else ("paused" if track.is_paused else "stopped")
                print(f"🎵 TURNTABLE {track_id}: Button pressed (current: {current_state})")
                
                # Use toggle_play_pause for proper pause/resume logic
                result = self.track_controller.toggle_play_pause(track_id)
                
                new_state = "playing" if track.is_playing else ("paused" if track.is_paused else "stopped")
                print(f"🎵 TURNTABLE {track_id}: {current_state} -> {new_state} (success: {result})")
        except Exception as e:
            print(f"Error controlling playback for Track {track_id}: {e}")
    
    def _on_turntable_vocal_mute(self, track_id: int):
        """Handle vocal mute button press from turntables"""
        try:
            print(f"🎤 TURNTABLE {track_id}: Vocal mute button pressed")
            result = self.track_controller.toggle_vocal_mute(track_id)
            
            # Update the turntable visual state
            turntable = self.turntable1 if track_id == 1 else self.turntable2
            is_muted = self.track_controller.is_vocal_muted(track_id)
            turntable.set_vocal_muted(is_muted)
            
            print(f"🎤 TURNTABLE {track_id}: Vocal mute {'ON' if is_muted else 'OFF'} (success: {result})")
        except Exception as e:
            print(f"Error controlling vocal mute for Track {track_id}: {e}")
    
    def _on_crossfader_change(self, position: float, mix_values: tuple):
        """Handle crossfader position change"""
        try:
            left_gain, right_gain = mix_values
            
            # Apply crossfader mix to audio engine
            if hasattr(self.track_controller.audio_engine, 'set_crossfader_mix'):
                self.track_controller.audio_engine.set_crossfader_mix(left_gain, right_gain)
            
            # Update volume sliders visual state to reflect crossfader mix
            if hasattr(self.volume_slider1, 'set_crossfader_gain'):
                self.volume_slider1.set_crossfader_gain(left_gain)
            if hasattr(self.volume_slider2, 'set_crossfader_gain'):
                self.volume_slider2.set_crossfader_gain(right_gain)
            
            print(f"🎚️ CROSSFADER: Position {position:.2f} -> L:{left_gain:.2f} R:{right_gain:.2f}")
            
        except Exception as e:
            print(f"Error handling crossfader change: {e}")
    
    def _on_turntable_position_change(self, track_id: int, time_delta: float):
        """Handle position change from turntable scratching with precise time-based control"""
        try:
            if track_id in self.track_controller.audio_engine.tracks:
                track = self.track_controller.audio_engine.tracks[track_id]
                if track.is_loaded:
                    # Calculate new position using direct time delta (not duration-relative)
                    current_pos = track.position
                    new_position = max(0.0, min(track.duration, current_pos + time_delta))
                    
                    # Always update visual position immediately for ultra-responsive feel
                    track.position = new_position
                    
                    # More responsive audio seeking with adaptive thresholds
                    abs_delta = abs(time_delta)
                    current_time_ms = time.time() * 1000
                    
                    # Adaptive seeking based on movement magnitude
                    if abs_delta > 0.01:  # Large movements - immediate audio seeking
                        seek_threshold = 50  # 50ms for big movements
                    elif abs_delta > 0.001:  # Medium movements - responsive seeking  
                        seek_threshold = 100  # 100ms for medium movements
                    else:  # Fine movements - less frequent seeking to avoid audio glitches
                        seek_threshold = 200  # 200ms for fine movements
                    
                    # Check if enough time has passed for audio seek
                    if current_time_ms - self.last_seek_time.get(track_id, 0) > seek_threshold:
                        # Perform actual audio seek with the new position
                        success = self.track_controller.seek_track(track_id, new_position)
                        self.last_seek_time[track_id] = current_time_ms
                        
                        if success and abs_delta > 0.005:  # Only log significant seeks
                            direction = "→" if time_delta > 0 else "←"
                            print(f"🎛️ T{track_id}: {direction} {new_position:.2f}s (Δ{time_delta:+.3f}s)")
                    
                    # Always update waveform position for smooth visual feedback
                    if track_id == 1 and hasattr(self, 'waveform1'):
                        self.waveform1.set_position(new_position / track.duration if track.duration > 0 else 0)
                    elif track_id == 2 and hasattr(self, 'waveform2'):
                        self.waveform2.set_position(new_position / track.duration if track.duration > 0 else 0)
                        if track.is_playing:
                            track.start_time = time.time() - new_position
                    
                    # Always update visual position for smooth feedback
                    normalized_pos = new_position / track.duration if track.duration > 0 else 0.0
                    
                    if track_id == 1:
                        self.waveform1.set_playback_position(normalized_pos)
                    elif track_id == 2:
                        self.waveform2.set_playback_position(normalized_pos)
                    
                    print(f"Track {track_id} scratched to position {new_position:.2f}s ({normalized_pos:.1%})")
        except Exception as e:
            print(f"Error handling position change for Track {track_id}: {e}")
    
    def update(self):
        """Update the main window state"""
        try:
            # Update waveform playback positions
            for track_id in [1, 2]:
                if track_id in self.track_controller.audio_engine.tracks:
                    track = self.track_controller.audio_engine.tracks[track_id]
                    if track.is_loaded:
                        # Get normalized position (0.0 to 1.0)
                        position = self.track_controller.audio_engine.get_track_position_normalized(track_id)
                        
                        # Update appropriate waveform
                        if track_id == 1:
                            self.waveform1.set_playback_position(position)
                            # Update live beat grid with metronome sync during playback
                            if track.is_playing:
                                self.waveform1.update_live_beat_grid()
                            # Update turntable spinning state
                            self.turntable1.is_playing = track.is_playing
                            self.turntable1.update(track.is_playing, track.bpm)
                            # Update hot cue panel loop position checking
                            self.hotcue_panel1.update()
                            
                            # Update live track audio data if enabled
                            if self.waveform1.show_live_track_audio and track.is_playing:
                                self._update_live_audio_data(track_id, track)
                                
                        elif track_id == 2:
                            self.waveform2.set_playback_position(position)
                            # Update live beat grid with metronome sync during playback
                            if track.is_playing:
                                self.waveform2.update_live_beat_grid()
                            # Update turntable spinning state
                            self.turntable2.is_playing = track.is_playing
                            self.turntable2.update(track.is_playing, track.bpm)
                            # Update hot cue panel loop position checking
                            self.hotcue_panel2.update()
                            
                            # Update live track audio data if enabled
                            if self.waveform2.show_live_track_audio and track.is_playing:
                                self._update_live_audio_data(track_id, track)
        except Exception as e:
            print(f"Error updating main window: {e}")
    
    def _update_live_audio_data(self, track_id: int, track):
        """Update live audio data for waveform visualization"""
        try:
            if track.custom_player and track.is_playing:
                # Try to get audio buffer from custom player
                audio_buffer = getattr(track.custom_player, 'get_current_audio_buffer', None)
                if audio_buffer:
                    buffer_data = audio_buffer()
                    if buffer_data is not None and len(buffer_data) > 0:
                        # Convert to mono if stereo
                        if len(buffer_data.shape) > 1:
                            buffer_data = np.mean(buffer_data, axis=1)
                        
                        # Update the appropriate waveform
                        if track_id == 1:
                            self.waveform1.update_live_audio_data(buffer_data)
                        elif track_id == 2:
                            self.waveform2.update_live_audio_data(buffer_data)
                else:
                    # Fallback: Generate simulated live audio based on track data
                    self._generate_simulated_live_audio(track_id, track)
            else:
                # Generate simulated live audio based on track data
                self._generate_simulated_live_audio(track_id, track)
                
        except Exception as e:
            print(f"Error updating live audio data for track {track_id}: {e}")
    
    def _generate_simulated_live_audio(self, track_id: int, track):
        """Generate simulated live audio data based on current track position"""
        try:
            if track.waveform_data is not None and len(track.waveform_data) > 0:
                # Get current position in the track
                position = self.track_controller.audio_engine.get_track_position_normalized(track_id)
                
                # Calculate sample index
                sample_start = int(position * len(track.waveform_data))
                sample_end = min(sample_start + 2048, len(track.waveform_data))
                
                if sample_end > sample_start:
                    # Extract current audio section
                    current_audio = track.waveform_data[sample_start:sample_end]
                    
                    # Add some variation based on playing state
                    if track.is_playing:
                        # Add slight amplitude variation to simulate real playback
                        variation = 0.1 * np.sin(pygame.time.get_ticks() * 0.01)
                        current_audio = current_audio * (1.0 + variation)
                    
                    # Update the appropriate waveform
                    if track_id == 1:
                        self.waveform1.update_live_audio_data(current_audio)
                    elif track_id == 2:
                        self.waveform2.update_live_audio_data(current_audio)
        except Exception as e:
            print(f"Error generating simulated live audio for track {track_id}: {e}")
    
    def _execute_keyboard_action(self, action: str):
        """Execute a keyboard-mapped action"""
        if action == "play_track1":
            self.track_controller.play_track(1)
        elif action == "play_track2":
            self.track_controller.play_track(2)
        elif action == "stop_track1":
            self.track_controller.stop_track(1)
        elif action == "stop_track2":
            self.track_controller.stop_track(2)
        elif action == "pause_track1":
            self.track_controller.pause_track(1)
        elif action == "pause_track2":
            self.track_controller.pause_track(2)
        elif action == "toggle_track1":
            self.track_controller.toggle_play_pause(1)
            # Update turntable visual state
            if 1 in self.track_controller.audio_engine.tracks:
                self.turntable1.is_playing = self.track_controller.audio_engine.tracks[1].is_playing
        elif action == "toggle_track2":
            self.track_controller.toggle_play_pause(2)
            # Update turntable visual state
            if 2 in self.track_controller.audio_engine.tracks:
                self.turntable2.is_playing = self.track_controller.audio_engine.tracks[2].is_playing
        elif action.startswith("oneshot_"):
            shot_name = action.replace("oneshot_", "")
            self.track_controller.play_one_shot(shot_name)
    
    def render(self):
        """Render the main window with cyberpunk theme"""
        # Clear screen with cyberpunk background
        self.screen.fill(self.theme.BACKGROUND)
        
        # Draw animated grid background
        current_time = time.time() - self.start_time
        grid_alpha = int(50 + 30 * math.sin(current_time * 0.5))
        grid_surface = self.grid_background.copy()
        grid_surface.set_alpha(grid_alpha)
        self.screen.blit(grid_surface, (0, 0))
        
        # Draw background panels with glow
        self._draw_panels()
        
        # Render components with cyberpunk theme
        self.track_browser.render(self.screen, self.fonts, self.theme)
        self.turntable1.render(self.screen, self.fonts, self.theme)
        self.turntable2.render(self.screen, self.fonts, self.theme)
        
        # Render beat countdown timers
        current_time = time.time()
        self.countdown1.draw(self.screen, current_time)
        self.countdown2.draw(self.screen, current_time)
        
        self.waveform1.render(self.screen, self.fonts, self.theme)  # Now renders its volume slider
        self.waveform2.render(self.screen, self.fonts, self.theme)  # Now renders its volume slider
        self.eq_panel1.render(self.screen, self.fonts, self.theme)
        self.eq_panel2.render(self.screen, self.fonts, self.theme)
        self.hotcue_panel1.render(self.screen, self.fonts, self.theme)
        self.hotcue_panel2.render(self.screen, self.fonts, self.theme)
        self.one_shot_panel.render(self.screen, self.fonts, self.theme)
        self.effects_panel1.render(self.screen, self.fonts, self.theme)
        self.effects_panel2.render(self.screen, self.fonts, self.theme)
        
        # Render BPM sync panel
        self.bpm_sync_panel.render(self.screen, self.fonts, self.theme)
        
        # Render manual tempo control panel
        self.manual_tempo_panel.draw(self.screen, self.theme, self.fonts)
        
        # Draw crossfader with professional controls
        self.crossfader.render(self.screen, self.theme)
        
        # Render grid overlay if enabled
        self.grid_system.render(self.screen)
        
        # Render layout editor overlay (must be last to appear on top)
        self.layout_editor.render_edit_overlay(self.screen)
    
    def _draw_panels(self):
        """Draw background panels with cyberpunk glow"""
        # Draw component background panels with neon borders
        for region_name, rect in self.regions.items():
            if region_name in ['turntable1', 'turntable2', 'eq1', 'eq2', 'track_browser']:
                # Draw panel background
                pygame.draw.rect(self.screen, self.theme.PANEL_BG, rect)
                
                # Choose neon color based on region
                if 'turntable1' in region_name or 'eq1' in region_name:
                    neon_color = self.theme.NEON_CYAN
                elif 'turntable2' in region_name or 'eq2' in region_name:
                    neon_color = self.theme.NEON_MAGENTA
                else:
                    neon_color = self.theme.NEON_GREEN
                
                # Draw neon border with glow
                self.theme.draw_neon_rect(self.screen, rect, neon_color, 2, True)
    
    def _draw_crossfader(self):
        """Draw the crossfader control with cyberpunk styling"""
        crossfader_rect = self.regions['crossfader']
        
        # Draw background with glow
        pygame.draw.rect(self.screen, self.theme.PANEL_BG, crossfader_rect)
        self.theme.draw_neon_rect(self.screen, crossfader_rect, self.theme.NEON_PURPLE, 2, True)
        
        # Draw slider track with neon effect
        track_rect = pygame.Rect(
            crossfader_rect.x + 10, 
            crossfader_rect.y + crossfader_rect.height // 2 - 2,
            crossfader_rect.width - 20, 4
        )
        pygame.draw.rect(self.screen, self.theme.NEON_PURPLE, track_rect)
        
        # Draw slider handle with pulsing glow
        position = self.track_controller.get_crossfader_position()
        handle_x = track_rect.x + (position + 1.0) / 2.0 * track_rect.width
        handle_rect = pygame.Rect(handle_x - 8, crossfader_rect.y + 5, 16, 30)
        
        # Animate handle color
        current_time_ms = int((time.time() - self.start_time) * 1000)
        handle_color = self.theme.animate_color(self.theme.NEON_YELLOW, current_time_ms, 3.0)
        
        # Draw handle with glow
        pygame.draw.rect(self.screen, handle_color, handle_rect)
        self.theme.draw_neon_rect(self.screen, handle_rect, handle_color, 1, True)
        
        # Draw label with neon text
        label_surface = self.theme.create_neon_text(self.fonts['small'], "CROSSFADER", self.theme.NEON_PURPLE, 2)
        label_rect = label_surface.get_rect(center=(crossfader_rect.centerx, crossfader_rect.y - 15))
        self.screen.blit(label_surface, label_rect)
    
    def _save_project_backup(self):
        """Save a complete project backup"""
        import shutil
        import datetime
        
        try:
            # Create backup directory name with timestamp
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_dir = f"backup_djproject_{timestamp}"
            
            # Create backup directory
            os.makedirs(backup_dir, exist_ok=True)
            
            # Save current configuration
            self.config_manager.save_config()
            
            # Copy important project files
            files_to_backup = [
                'config.json',
                'track_library.json',
                'main.py',
                'requirements.txt',
                'README.md',
                'USAGE_GUIDE.md'
            ]
            
            copied_files = []
            for file in files_to_backup:
                if os.path.exists(file):
                    shutil.copy2(file, backup_dir)
                    copied_files.append(file)
            
            # Copy src directory
            if os.path.exists('src'):
                shutil.copytree('src', os.path.join(backup_dir, 'src'))
                copied_files.append('src/')
            
            # Copy assets directory (if it exists and is not too large)
            if os.path.exists('assets'):
                shutil.copytree('assets', os.path.join(backup_dir, 'assets'))
                copied_files.append('assets/')
            
            print(f"🚀 PROJECT BACKUP SAVED TO: {backup_dir}")
            print(f"📦 Backed up files: {', '.join(copied_files)}")
            print(f"💾 Configuration automatically saved!")
            
        except Exception as e:
            print(f"❌ Error creating project backup: {e}")
    
    def _show_help(self):
        """Display help information with save options"""
        print("\n🎵 DJ MIXING TABLE - HELP & SAVE OPTIONS 🎵")
        print("=" * 50)
        print("💾 SAVE OPTIONS:")
        print("  Ctrl+S              - Save configuration")
        print("  Ctrl+Shift+S        - Create project backup")
        print("  (Auto-save on exit) - Configuration saved automatically")
        print()
        print("🎛️  CONTROLS:")
        print("  Space               - Play/Pause Track 1")
        print("  1/2                 - Load test tracks")
        print("  I                   - Import tracks")
        print("  R                   - Refresh library")
        print("  +/-                 - Zoom waveforms")
        print("  0                   - Reset zoom")
        print("  F1                  - Show this help")
        print()
        print("🎤 VOCAL CONTROLS:")
        print("  V                   - Toggle vocal mute Track 1")
        print("  B                   - Toggle vocal mute Track 2")
        print("  M                   - Toggle vocal mute BOTH tracks")
        print()
        print("🎤 LIVE MICROPHONE:")
        print("  F5                  - Toggle microphone input Track 1")
        print("  F6                  - Toggle microphone input Track 2")
        print("  F7                  - Switch Track 1 mic mode (waveform/spectrum)")
        print("  F8                  - Switch Track 2 mic mode (waveform/spectrum)")
        print()
        print("🎵 LIVE TRACK AUDIO:")
        print("  F9                  - Toggle Track 1 live audio visualization")
        print("  F10                 - Toggle Track 2 live audio visualization")
        print("  (Shows actual playing music in real-time)")
        print()
        print("�️ ADVANCED TURNTABLE CONTROLS:")
        print("  Q                   - Cycle Track 1 sensitivity (Fine→Medium→Coarse)")
        print("  W                   - Cycle Track 2 sensitivity (Fine→Medium→Coarse)")
        print("  E                   - Set BOTH turntables to FINE mode (beat matching)")
        print("  D                   - Set BOTH turntables to MEDIUM mode (normal DJ)")
        print("  X                   - Set BOTH turntables to COARSE mode (navigation)")
        print()
        print("🎵 PITCH BEND (for beat matching):")
        print("  Z                   - Track 1 pitch bend DOWN")
        print("  A                   - Track 1 pitch bend UP")
        print("  , (comma)           - Track 2 pitch bend DOWN")
        print("  . (period)          - Track 2 pitch bend UP")
        print()
        print("💡 TURNTABLE MODES:")
        print("  FINE:    Ultra-precise for beat matching (1 rotation = 0.1s)")
        print("  MEDIUM:  Normal DJ scratching (1 rotation = 2s)")
        print("  COARSE:  Quick track navigation (1 rotation = 10s)")
        print("  Auto-adapts based on movement speed!")
        print()
        print("�🎧 CYBERPUNK MODE ACTIVE! 🌟")
        print()
        print("📐 GRID SYSTEM:")
        print("  G                   - Toggle visual grid overlay")
        print("  Grid shows numbered cells for precise layout positioning")
        print("=" * 50)
    
    def _handle_manual_bpm_change(self, track_id: int, bpm: float):
        """Handle manual BPM change from tempo control panel"""
        try:
            # Sync track to new BPM using the audio engine
            success = self.track_controller.audio_engine.sync_track_to_bpm(track_id, bpm)
            if success:
                # Update waveform display with new BPM
                track = self.track_controller.audio_engine.tracks[track_id]
                if track_id == 1:
                    self.waveform1.set_track_info(track.bpm, track.duration)
                elif track_id == 2:
                    self.waveform2.set_track_info(track.bpm, track.duration)
                
                # Update BPM sync panel
                self.bpm_sync_panel.set_track_bpm(track_id - 1, track.bpm)
                
                print(f"Manual BPM change: Track {track_id} set to {bpm:.1f} BPM (ratio: {track.tempo_ratio:.3f})")
            else:
                print(f"Failed to manually set Track {track_id} to {bpm:.1f} BPM")
        except Exception as e:
            print(f"Error handling manual BPM change for Track {track_id}: {e}")
    
    def _handle_manual_sync_request(self):
        """Handle sync request from manual tempo panel"""
        try:
            self.track_controller.audio_engine.auto_sync_to_faster_track()
            
            # Update waveform displays for both tracks
            for i, track in enumerate(self.track_controller.audio_engine.tracks.values()):
                if track:
                    if i == 0:
                        self.waveform1.set_track_info(track.bpm, track.duration)
                        self.manual_tempo_panel.set_track_bpm(1, track.bpm, self.manual_tempo_panel.original_track1_bpm)
                    elif i == 1:
                        self.waveform2.set_track_info(track.bpm, track.duration)
                        self.manual_tempo_panel.set_track_bpm(2, track.bpm, self.manual_tempo_panel.original_track2_bpm)
                        
                    # Update BPM sync panel
                    self.bpm_sync_panel.set_track_bpm(i, track.bpm)
            
            print("Auto-sync complete - tracks synchronized to faster BPM")
        except Exception as e:
            print(f"Error handling manual sync request: {e}")
    
    def cleanup(self):
        """Clean up resources when closing the application"""
        try:
            print("🧹 Cleaning up main window resources...")
            
            # Clean up microphone analyzer
            cleanup_microphone_analyzer()
            
            # Clean up track controller and audio engine
            if hasattr(self.track_controller, 'cleanup'):
                self.track_controller.cleanup()
            
            print("✅ Main window cleanup completed")
            
        except Exception as e:
            print(f"❌ Error during cleanup: {e}")