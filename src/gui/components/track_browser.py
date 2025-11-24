"""
Track Browser Widget - Music Library Interface

Provides a browsable interface for the track library with search and loading capabilities.
"""

import pygame
import os
import tkinter as tk
from tkinter import filedialog
from typing import List, Optional, Tuple, Dict, Any

# Import the real track library
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from src.utils.track_library import TrackLibrary, Track


class TrackBrowserWidget:
    """Widget for browsing and selecting tracks from the library"""
    
    def __init__(self, rect: pygame.Rect):
        """Initialize the track browser"""
        self.rect = rect
        self.library = TrackLibrary()  # Use the real track library with persistence
        
        # Display settings
        self.visible_tracks = 8  # Reduced to make room for import button
        self.scroll_offset = 0
        self.selected_track_index = -1
        self.track_height = 25
        self.header_height_item = 30  # Height for BPM category headers
        self.search_query = ""
        self.search_active = False
        
        # BPM categorization
        self.bpm_categories = {}  # {bpm: [tracks]}
        self.display_items = []  # List of items to display (headers and tracks)
        self.selected_item_index = -1
        
        # Click handling
        self.last_click_time = 0
        self.click_delay = 100  # Reduced from 200ms for more responsive clicking
        self.double_click_threshold = 300  # Allow for actual double-clicks
        
        # Drag and drop state
        self.dragging_track = None
        self.drag_start_pos = None
        self.drag_offset = (0, 0)
        
        # Layout (optimized for 280px width)
        self.header_height = 90  # Increased for import button
        self.search_height = 30
        self.track_list_rect = pygame.Rect(
            rect.x + 5,
            rect.y + self.header_height,
            rect.width - 20,  # Space for scrollbar
            rect.height - self.header_height - 10
        )
        
        # Search box (wider to show more text)
        self.search_rect = pygame.Rect(
            rect.x + 5,
            rect.y + 25,
            rect.width - 90,  # Make room for buttons
            self.search_height
        )
        
        # Import button (better sized for 280px width)
        self.import_rect = pygame.Rect(
            rect.x + rect.width - 80,
            rect.y + 25,
            35,  # Wider button
            self.search_height
        )
        
        # Refresh button (repositioned)
        self.refresh_rect = pygame.Rect(
            rect.x + rect.width - 40,
            rect.y + 25,
            35,  # Wider button
            self.search_height
        )
        
        # Clear button (repositioned)
        self.clear_rect = pygame.Rect(
            rect.x + 5,
            rect.y + 60,
            50,  # Normal button size
            25
        )
        
        # Instructions text area (more space for text)
        self.instructions_rect = pygame.Rect(
            rect.x + 60,
            rect.y + 60,
            rect.width - 65,
            25
        )
        
        # Get initial tracks
        self.filtered_tracks = self.library.get_tracks()
        self._organize_tracks_by_bpm()
        
        # Register callback for when track analysis completes
        self.library.add_analysis_callback(self.refresh_bpm_organization)
        
        # Initialize tkinter for file dialogs (hidden)
        self.tk_root = tk.Tk()
        self.tk_root.withdraw()  # Hide the main tkinter window
        
        print(f"Track browser initialized with {len(self.filtered_tracks)} tracks")
    
    def _organize_tracks_by_bpm(self):
        """Organize tracks by BPM categories"""
        self.bpm_categories = {}
        self.display_items = []
        
        # Group tracks by BPM (rounded to nearest integer)
        for track in self.filtered_tracks:
            if track.is_analyzed and track.bpm > 0:
                bpm_key = round(track.bpm)
                if bpm_key not in self.bpm_categories:
                    self.bpm_categories[bpm_key] = []
                self.bpm_categories[bpm_key].append(track)
            else:
                # Put unanalyzed tracks in a special category
                if 'Unknown' not in self.bpm_categories:
                    self.bpm_categories['Unknown'] = []
                self.bpm_categories['Unknown'].append(track)
        
        # Sort BPM categories and create display list
        sorted_bpms = []
        for bpm in self.bpm_categories.keys():
            if bpm != 'Unknown':
                sorted_bpms.append(bpm)
        sorted_bpms.sort()
        
        # Add Unknown category at the end if it exists
        if 'Unknown' in self.bpm_categories:
            sorted_bpms.append('Unknown')
        
        # Build display items list (headers and tracks)
        for bpm in sorted_bpms:
            tracks = self.bpm_categories[bpm]
            if tracks:  # Only show categories that have tracks
                # Add BPM header
                header_text = f"{bpm} BPM" if bpm != 'Unknown' else "Unknown BPM"
                self.display_items.append({
                    'type': 'header',
                    'text': header_text,
                    'bpm': bpm,
                    'track_count': len(tracks)
                })
                
                # Add tracks under this BPM
                for track in tracks:
                    self.display_items.append({
                        'type': 'track',
                        'track': track,
                        'bpm': bpm
                    })
        
        # Update visible items count
        self.visible_tracks = min(8, len(self.display_items))
    
    def handle_event(self, event: pygame.event.Event) -> Optional[Track]:
        """Handle events and return track if one should be loaded"""
        if event.type == pygame.KEYDOWN and self.search_active:
            if event.key == pygame.K_BACKSPACE:
                self.search_query = self.search_query[:-1]
                self._update_filtered_tracks()
            elif event.key == pygame.K_RETURN:
                self.search_active = False
                self._update_filtered_tracks()
            elif event.unicode.isprintable():
                self.search_query += event.unicode
                self._update_filtered_tracks()
        
        elif event.type == pygame.KEYDOWN and not self.search_active:
            # Track browser keyboard shortcuts
            if event.key == pygame.K_r and pygame.key.get_pressed()[pygame.K_LCTRL]:
                # Ctrl+R: Force re-analyze selected track
                selected_track = self.get_selected_track()
                if selected_track:
                    self.force_reanalyze_track(selected_track)
                return None
            elif event.key == pygame.K_r and pygame.key.get_pressed()[pygame.K_LSHIFT]:
                # Shift+R: Force re-analyze all tracks
                self.force_reanalyze_all_tracks()
                return None
                
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                mouse_pos = event.pos
                
                # Check search box click
                if self.search_rect.collidepoint(mouse_pos):
                    self.search_active = True
                    return None
                
                # Check import button
                elif self.import_rect.collidepoint(mouse_pos):
                    self.import_tracks()
                    return None
                
                # Check refresh button
                elif self.refresh_rect.collidepoint(mouse_pos):
                    self.refresh_library()
                    return None
                
                # Check clear button
                elif self.clear_rect.collidepoint(mouse_pos):
                    self.search_query = ""
                    self.search_active = False
                    self._update_filtered_tracks()
                    return None
                
                # Check track list click
                elif self.track_list_rect.collidepoint(mouse_pos):
                    item_index = self._get_item_index_at_position(mouse_pos)
                    if 0 <= item_index < len(self.display_items):
                        current_time = pygame.time.get_ticks()
                        item = self.display_items[item_index]
                        
                        # Only handle clicks on tracks, not headers
                        if item['type'] == 'track':
                            self.selected_item_index = item_index
                            self.dragging_track = item['track']
                            self.drag_start_pos = mouse_pos
                            self.drag_offset = (0, 0)
                            self.last_click_time = current_time
                            
                            print(f"Selected track: {self.dragging_track.get_display_name()}")
                            print(f"Ready to drag: {self.dragging_track.get_display_name()}")
                        return None
                
                # Click outside search box
                else:
                    self.search_active = False
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and self.dragging_track:
                # Return the track for loading
                track = self.dragging_track
                self.dragging_track = None
                self.drag_start_pos = None
                print(f"Dropped track: {track.get_display_name()}")
                return track
        
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging_track and self.drag_start_pos:
                # Update drag offset for visual feedback
                current_pos = event.pos
                self.drag_offset = (
                    current_pos[0] - self.drag_start_pos[0],
                    current_pos[1] - self.drag_start_pos[1]
                )
        
        elif event.type == pygame.MOUSEWHEEL:
            if self.track_list_rect.collidepoint(pygame.mouse.get_pos()):
                self.scroll_offset = max(0, min(
                    len(self.display_items) - self.visible_tracks,
                    self.scroll_offset - event.y
                ))
        
        return None
    
    def _get_item_index_at_position(self, mouse_pos: Tuple[int, int]) -> int:
        """Get display item index at mouse position"""
        relative_y = mouse_pos[1] - self.track_list_rect.y
        
        # Calculate based on item type (headers are taller)
        current_y = 0
        for i, item in enumerate(self.display_items[self.scroll_offset:], self.scroll_offset):
            item_height = self.header_height_item if item['type'] == 'header' else self.track_height
            if current_y <= relative_y < current_y + item_height:
                return i
            current_y += item_height
        
        return -1
    
    def _update_filtered_tracks(self):
        """Update filtered tracks based on search query and reorganize by BPM"""
        if self.search_query.strip():
            self.filtered_tracks = self.library.search_tracks(self.search_query)
        else:
            self.filtered_tracks = self.library.get_tracks()
        
        # Reorganize tracks by BPM
        self._organize_tracks_by_bpm()
        
        # Reset scroll if needed
        max_scroll = max(0, len(self.display_items) - self.visible_tracks)
        self.scroll_offset = min(self.scroll_offset, max_scroll)
    
    def force_reanalyze_track(self, track):
        """Force re-analysis of a specific track"""
        if track:
            print(f"Force re-analyzing track: {track.get_display_name()}")
            track.is_analyzed = False  # Reset analysis flag
            
            def analyze_and_refresh():
                track.analyze_audio()
                self.library.save_library()
                # Refresh BPM organization after analysis
                self.refresh_bpm_organization()
                print(f"Re-analysis complete for: {track.get_display_name()}")
            
            import threading
            threading.Thread(target=analyze_and_refresh, daemon=True).start()
    
    def force_reanalyze_all_tracks(self):
        """Force re-analysis of all tracks"""
        tracks = self.library.get_tracks()
        print(f"Force re-analyzing {len(tracks)} tracks...")
        
        def analyze_all_and_refresh():
            for track in tracks:
                track.is_analyzed = False
                track.analyze_audio()
            
            self.library.save_library()
            self.refresh_bpm_organization()
            print("Re-analysis complete for all tracks")
        
        import threading
        threading.Thread(target=analyze_all_and_refresh, daemon=True).start()
    
    def refresh_bpm_organization(self):
        """Refresh the BPM organization without full library refresh"""
        self._organize_tracks_by_bpm()
        
        # Reset scroll if needed
        max_scroll = max(0, len(self.display_items) - self.visible_tracks)
        self.scroll_offset = min(self.scroll_offset, max_scroll)
        
        print(f"BPM organization refreshed: {len(self.bpm_categories)} categories")
    
    def refresh_library(self):
        """Refresh the track library"""
        self.library.refresh_library()
        self._update_filtered_tracks()
        print(f"Library refreshed: {len(self.filtered_tracks)} tracks in {len(self.bpm_categories)} BPM categories")
    
    def import_tracks(self):
        """Open file dialog to import tracks"""
        try:
            file_types = [
                ("Audio Files", "*.mp3 *.wav *.flac *.ogg *.m4a *.aac"),
                ("MP3 Files", "*.mp3"),
                ("WAV Files", "*.wav"),
                ("FLAC Files", "*.flac"),
                ("All Files", "*.*")
            ]
            
            file_paths = filedialog.askopenfilenames(
                title="Import Audio Tracks",
                filetypes=file_types,
                parent=self.tk_root
            )
            
            if file_paths:
                imported_count = 0
                for file_path in file_paths:
                    if self.add_track_file(file_path):
                        imported_count += 1
                
                print(f"Imported {imported_count} tracks from {len(file_paths)} selected files")
                self._update_filtered_tracks()  # This will reorganize by BPM
                
                # Force immediate BPM refresh in case tracks were already analyzed
                self.refresh_bpm_organization()
                
        except Exception as e:
            print(f"Error importing tracks: {e}")
    
    def add_track_file(self, file_path: str) -> bool:
        """Add a track file to the library"""
        track = self.library.add_track(file_path)
        if track:
            print(f"Added to library: {track.get_display_name()}")
            return True
        return False
    
    def render(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Render the track browser"""
        # Draw background
        pygame.draw.rect(screen, theme['panel'], self.rect)
        pygame.draw.rect(screen, theme['border'], self.rect, 2)
        
        # Draw title with purple outline like the EQ title
        title_surface = theme.create_auto_neon_text(fonts['medium'], "TRACK LIBRARY", theme.NEON_PURPLE)
        title_rect = title_surface.get_rect(center=(self.rect.centerx, self.rect.y + 12))
        screen.blit(title_surface, title_rect)
        
        # Draw search box
        search_color = theme['accent'] if self.search_active else theme['border']
        pygame.draw.rect(screen, theme['background'], self.search_rect)
        pygame.draw.rect(screen, search_color, self.search_rect, 2)
        
        # Draw search text with crisp neon effect
        search_display = self.search_query if self.search_query else "Search tracks..."
        search_text_color = theme.TEXT_PRIMARY if self.search_query else theme.TEXT_SECONDARY
        search_surface = theme.create_crisp_neon_text(fonts['small'], search_display, search_text_color, 1)
        search_text_rect = search_surface.get_rect(
            left=self.search_rect.x + 5,
            centery=self.search_rect.centery
        )
        screen.blit(search_surface, search_text_rect)
        
        # Draw import button
        pygame.draw.rect(screen, theme['accent'], self.import_rect)
        pygame.draw.rect(screen, theme['border'], self.import_rect, 2)
        import_surface = theme.create_crisp_neon_text(fonts['small'], "Add", theme.TEXT_PRIMARY, 1)
        import_text_rect = import_surface.get_rect(center=self.import_rect.center)
        screen.blit(import_surface, import_text_rect)
        
        # Draw refresh button
        pygame.draw.rect(screen, theme['accent'], self.refresh_rect)
        pygame.draw.rect(screen, theme['border'], self.refresh_rect, 2)
        refresh_surface = theme.create_crisp_neon_text(fonts['small'], "Ref", theme.TEXT_PRIMARY, 1)
        refresh_text_rect = refresh_surface.get_rect(center=self.refresh_rect.center)
        screen.blit(refresh_surface, refresh_text_rect)
        
        # Draw clear button
        pygame.draw.rect(screen, theme['red'], self.clear_rect)
        pygame.draw.rect(screen, theme['border'], self.clear_rect, 2)
        clear_surface = theme.create_crisp_neon_text(fonts['small'], "Clear", theme.TEXT_PRIMARY, 1)
        clear_text_rect = clear_surface.get_rect(center=self.clear_rect.center)
        screen.blit(clear_surface, clear_text_rect)
        
        # Draw instructions (better text for wider area) with crisp neon text
        instructions = "Ctrl+R: Re-analyze | Shift+R: Re-analyze All"
        instructions_surface = theme.create_auto_neon_text(fonts['small'], instructions, theme.TEXT_SECONDARY)
        instructions_text_rect = instructions_surface.get_rect(
            left=self.instructions_rect.x,
            centery=self.instructions_rect.centery
        )
        screen.blit(instructions_surface, instructions_text_rect)
        
        # Draw track list background
        pygame.draw.rect(screen, theme['background'], self.track_list_rect)
        pygame.draw.rect(screen, theme['border'], self.track_list_rect, 1)
        
        # Draw tracks
        self._draw_track_list(screen, fonts, theme)
        
        # Draw scrollbar if needed
        if len(self.display_items) > self.visible_tracks:
            self._draw_scrollbar(screen, theme)
        
        # Draw track count
        track_count = len([item for item in self.display_items if item['type'] == 'track'])
        bpm_count = len([item for item in self.display_items if item['type'] == 'header'])
        count_surface = theme.create_auto_neon_text(fonts['small'], f"{track_count} tracks | {bpm_count} BPMs", theme.TEXT_SECONDARY)
        count_rect = count_surface.get_rect(
            right=self.rect.right - 10,
            bottom=self.rect.bottom - 5
        )
        screen.blit(count_surface, count_rect)
        
        # Draw drag feedback
        if self.dragging_track and self.drag_start_pos:
            self._draw_drag_feedback(screen, fonts, theme)
    
    def _draw_track_list(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Draw the list of BPM categories and tracks"""
        current_y = self.track_list_rect.y
        
        visible_end = min(self.scroll_offset + self.visible_tracks, len(self.display_items))
        
        for i in range(self.scroll_offset, visible_end):
            if i >= len(self.display_items):
                break
                
            item = self.display_items[i]
            
            if item['type'] == 'header':
                # Draw BPM category header
                header_rect = pygame.Rect(
                    self.track_list_rect.x,
                    current_y,
                    self.track_list_rect.width,
                    self.header_height_item
                )
                
                # Header background (darker)
                header_color = (
                    int(theme['panel'][0] * 0.7),
                    int(theme['panel'][1] * 0.7), 
                    int(theme['panel'][2] * 0.7)
                )
                pygame.draw.rect(screen, header_color, header_rect)
                pygame.draw.rect(screen, theme['accent'], header_rect, 2)
                
                # Header text with purple outline like the EQ title
                header_text = f"{item['text']} ({item['track_count']} tracks)"
                header_surface = theme.create_auto_neon_text(fonts['medium'], header_text, theme.NEON_PURPLE)
                header_text_rect = header_surface.get_rect(
                    left=header_rect.x + 10,
                    centery=header_rect.centery
                )
                screen.blit(header_surface, header_text_rect)
                
                current_y += self.header_height_item
                
            elif item['type'] == 'track':
                # Draw track item
                track = item['track']
                track_rect = pygame.Rect(
                    self.track_list_rect.x + 15,  # Indent tracks under headers
                    current_y,
                    self.track_list_rect.width - 15,
                    self.track_height
                )
                
                # Highlight selected track
                if i == self.selected_item_index:
                    pygame.draw.rect(screen, theme['accent'], track_rect)
                    text_color = theme['background']
                else:
                    text_color = theme['text']
                
                # Draw track info (without BPM since it's in the header) with RGB outline text
                display_name = track.get_display_name()
                if len(display_name) > 35:  # Shorter limit due to indentation
                    display_name = display_name[:32] + "..."
                
                # Use purple outline like the EQ title for track names
                track_surface = theme.create_auto_neon_text(fonts['small'], display_name, theme.NEON_PURPLE)
                track_text_rect = track_surface.get_rect(
                    left=track_rect.x + 5,
                    centery=track_rect.centery
                )
                screen.blit(track_surface, track_text_rect)
                
                # Draw duration on the right (no BPM needed here) with crisp neon text
                if track.duration > 0:
                    duration_text = track.get_duration_string()
                    duration_surface = theme.create_auto_neon_text(fonts['small'], duration_text, text_color)
                    duration_rect = duration_surface.get_rect(
                        right=track_rect.right - 5,
                        centery=track_rect.centery
                    )
                    screen.blit(duration_surface, duration_rect)
                
                # Draw separator line for tracks
                if i < len(self.display_items) - 1:
                    next_item = self.display_items[i + 1]
                    if next_item['type'] == 'track':  # Only if next item is also a track
                        pygame.draw.line(
                            screen, theme['border'],
                            (track_rect.x, track_rect.bottom),
                            (track_rect.right, track_rect.bottom), 1
                        )
                
                current_y += self.track_height
    
    def _draw_scrollbar(self, screen: pygame.Surface, theme):
        """Draw scrollbar for item list"""
        scrollbar_width = 15
        scrollbar_rect = pygame.Rect(
            self.track_list_rect.right + 2,
            self.track_list_rect.y,
            scrollbar_width,
            self.track_list_rect.height
        )
        
        # Scrollbar background
        pygame.draw.rect(screen, theme['background'], scrollbar_rect)
        pygame.draw.rect(screen, theme['border'], scrollbar_rect, 1)
        
        # Scrollbar thumb
        if len(self.display_items) > 0:
            thumb_height = max(20, 
                             int(self.visible_tracks / len(self.display_items) * scrollbar_rect.height))
            thumb_y = scrollbar_rect.y + int(
                self.scroll_offset / len(self.display_items) * scrollbar_rect.height
            )
            
            thumb_rect = pygame.Rect(
                scrollbar_rect.x + 2,
                thumb_y,
                scrollbar_rect.width - 4,
                thumb_height
            )
            
            pygame.draw.rect(screen, theme['accent'], thumb_rect)
    
    def _draw_drag_feedback(self, screen: pygame.Surface, fonts: Dict[str, pygame.font.Font], theme):
        """Draw visual feedback during drag operations"""
        if not self.dragging_track or not self.drag_start_pos:
            return
        
        mouse_pos = pygame.mouse.get_pos()
        
        # Draw drag preview box
        preview_width = 200
        preview_height = 30
        preview_rect = pygame.Rect(
            mouse_pos[0] + 10,
            mouse_pos[1] - preview_height // 2,
            preview_width,
            preview_height
        )
        
        # Semi-transparent background
        preview_surface = pygame.Surface((preview_width, preview_height))
        preview_surface.set_alpha(200)
        preview_surface.fill(theme['accent'])
        screen.blit(preview_surface, preview_rect)
        
        # Border
        pygame.draw.rect(screen, theme['text'], preview_rect, 2)
        
        # Track name
        track_name = self.dragging_track.get_display_name()
        if len(track_name) > 25:
            track_name = track_name[:22] + "..."
        
        drag_text = fonts['small'].render(track_name, True, theme['text'])
        drag_text_rect = drag_text.get_rect(center=preview_rect.center)
        screen.blit(drag_text, drag_text_rect)
        
        # Draw connection line from original position to mouse
        if abs(self.drag_offset[0]) > 5 or abs(self.drag_offset[1]) > 5:
            pygame.draw.line(
                screen, theme['accent'],
                self.drag_start_pos, mouse_pos, 2
            )
    
    def get_selected_track(self) -> Optional[Track]:
        """Get currently selected track"""
        if 0 <= self.selected_item_index < len(self.display_items):
            item = self.display_items[self.selected_item_index]
            if item['type'] == 'track':
                return item['track']
        return None
    
    def is_dragging(self) -> bool:
        """Check if currently dragging a track"""
        return self.dragging_track is not None
