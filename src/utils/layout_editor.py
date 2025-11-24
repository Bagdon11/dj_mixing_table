#!/usr/bin/env python3
"""
Layout Editor for DJ Mixing Table
Allows dragging, resizing, and saving custom layouts for all components
"""

import pygame
import json
import os
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass

@dataclass
class ComponentInfo:
    """Information about a draggable/resizable component"""
    name: str
    rect: pygame.Rect
    min_width: int = 50
    min_height: int = 50
    max_width: int = 800
    max_height: int = 600
    resizable: bool = True
    draggable: bool = True
    snap_to_grid: bool = True

class LayoutEditor:
    """
    Interactive layout editor for DJ components
    Features:
    - Drag and drop components
    - Resize components with handles
    - Grid snapping
    - Save/load layouts
    - Visual feedback
    """
    
    def __init__(self, grid_size: int = 10):
        self.grid_size = grid_size
        self.edit_mode = False  # Start disabled by default
        self.selected_component = None
        self.drag_offset = (0, 0)
        self.resize_handle = None
        self.components: Dict[str, ComponentInfo] = {}
        self.layout_file = "custom_layout.json"
        
        # Layout presets (1-9)
        self.current_preset = 1
        self.max_presets = 9
        
        # Notification system
        self.notification_text = ""
        self.notification_timer = 0
        self.notification_duration = 3000  # 3 seconds in milliseconds
        
        # Visual settings
        self.selection_color = (0, 255, 255)  # Cyan
        self.grid_color = (40, 40, 60)  # Dark grid
        self.handle_color = (255, 255, 0)  # Yellow resize handles
        self.handle_size = 12  # Larger resize handles
        self.notification_color = (0, 255, 0)  # Green for notifications
        
        # Resize handle positions (relative to component)
        self.resize_handles = [
            'top-left', 'top-right', 'bottom-left', 'bottom-right',
            'top', 'bottom', 'left', 'right'
        ]
        
    def register_component(self, name: str, rect: pygame.Rect, **kwargs):
        """Register a component for editing"""
        self.components[name] = ComponentInfo(
            name=name,
            rect=rect.copy(),
            **kwargs
        )
        
    def toggle_edit_mode(self):
        """Toggle between normal and edit mode"""
        self.edit_mode = not self.edit_mode
        if not self.edit_mode:
            self.selected_component = None
            self.resize_handle = None
        print(f"Layout Editor: {'ON' if self.edit_mode else 'OFF'}")
        
    def handle_mouse_down(self, pos: Tuple[int, int], button: int) -> bool:
        """Handle mouse down events in edit mode"""
        if not self.edit_mode:
            return False
            
        if button == 1:  # Left click
            # Check for resize handle click first
            if self.selected_component:
                handle = self._get_resize_handle_at_pos(pos)
                if handle:
                    self.resize_handle = handle
                    return True
            
            # Check for component selection
            clicked_component = self._get_component_at_pos(pos)
            if clicked_component:
                self.selected_component = clicked_component
                comp = self.components[clicked_component]
                self.drag_offset = (pos[0] - comp.rect.x, pos[1] - comp.rect.y)
                return True
            else:
                self.selected_component = None
                
        return True  # Consume event in edit mode
        
    def handle_mouse_up(self, pos: Tuple[int, int], button: int) -> bool:
        """Handle mouse up events in edit mode"""
        if not self.edit_mode:
            return False
            
        if button == 1:  # Left click
            self.resize_handle = None
            
        return True  # Consume event in edit mode
        
    def handle_mouse_motion(self, pos: Tuple[int, int], buttons: Tuple[bool, ...]) -> bool:
        """Handle mouse motion events in edit mode"""
        if not self.edit_mode:
            return False
            
        if buttons[0]:  # Left button held
            if self.selected_component and self.resize_handle:
                # Resize mode
                self._resize_component(pos)
                return True
            elif self.selected_component:
                # Drag mode
                self._drag_component(pos)
                return True
                
        return True  # Consume event in edit mode
        
    def handle_key_down(self, key: int) -> bool:
        """Handle keyboard events in edit mode"""
        if not self.edit_mode:
            return False
            
        if key == pygame.K_DELETE and self.selected_component:
            # Reset component to default size/position
            self._reset_component()
            return True
        elif key == pygame.K_s and pygame.key.get_pressed()[pygame.K_LCTRL]:
            # Ctrl+S to save current layout to current preset
            self.save_layout_preset(self.current_preset)
            self.show_notification(f"Layout saved to preset {self.current_preset}")
            return True
        elif key == pygame.K_l and pygame.key.get_pressed()[pygame.K_LCTRL]:
            # Ctrl+L to load current preset
            if self.load_layout_preset(self.current_preset):
                self.show_notification(f"Loaded layout preset {self.current_preset}")
            else:
                self.show_notification(f"Preset {self.current_preset} not found")
            return True
        elif key == pygame.K_g:
            # Toggle grid snapping
            if self.selected_component:
                comp = self.components[self.selected_component]
                comp.snap_to_grid = not comp.snap_to_grid
                print(f"Grid snap {'ON' if comp.snap_to_grid else 'OFF'} for {comp.name}")
            return True
        elif pygame.K_1 <= key <= pygame.K_9:
            # Number keys 1-9 for layout presets
            preset_num = key - pygame.K_1 + 1
            
            if pygame.key.get_pressed()[pygame.K_LSHIFT]:
                # Shift+Number: Save current layout to preset
                self.save_layout_preset(preset_num)
                self.show_notification(f"Layout saved to preset {preset_num}")
            else:
                # Number only: Load preset
                if self.load_layout_preset(preset_num):
                    self.current_preset = preset_num
                    self.show_notification(f"Loaded layout preset {preset_num}")
                else:
                    self.show_notification(f"Preset {preset_num} not found")
            return True
            
        return False
    
    def show_notification(self, message: str):
        """Show a notification message"""
        self.notification_text = message
        self.notification_timer = pygame.time.get_ticks()
        print(message)  # Also print to console
        
    def update_notifications(self):
        """Update notification timer"""
        if self.notification_text and pygame.time.get_ticks() - self.notification_timer > self.notification_duration:
            self.notification_text = ""
        
    def _get_component_at_pos(self, pos: Tuple[int, int]) -> Optional[str]:
        """Find component at given position"""
        for name, comp in self.components.items():
            if comp.rect.collidepoint(pos):
                return name
        return None
        
    def _get_resize_handle_at_pos(self, pos: Tuple[int, int]) -> Optional[str]:
        """Check if position is over a resize handle"""
        if not self.selected_component:
            return None
            
        comp = self.components[self.selected_component]
        if not comp.resizable:
            return None
            
        handles = self._get_resize_handle_rects(comp.rect)
        for handle_name, handle_rect in handles.items():
            if handle_rect.collidepoint(pos):
                return handle_name
        return None
        
    def _get_resize_handle_rects(self, rect: pygame.Rect) -> Dict[str, pygame.Rect]:
        """Get rectangles for all resize handles"""
        s = self.handle_size
        handles = {}
        
        # Corner handles
        handles['top-left'] = pygame.Rect(rect.left - s//2, rect.top - s//2, s, s)
        handles['top-right'] = pygame.Rect(rect.right - s//2, rect.top - s//2, s, s)
        handles['bottom-left'] = pygame.Rect(rect.left - s//2, rect.bottom - s//2, s, s)
        handles['bottom-right'] = pygame.Rect(rect.right - s//2, rect.bottom - s//2, s, s)
        
        # Edge handles
        handles['top'] = pygame.Rect(rect.centerx - s//2, rect.top - s//2, s, s)
        handles['bottom'] = pygame.Rect(rect.centerx - s//2, rect.bottom - s//2, s, s)
        handles['left'] = pygame.Rect(rect.left - s//2, rect.centery - s//2, s, s)
        handles['right'] = pygame.Rect(rect.right - s//2, rect.centery - s//2, s, s)
        
        return handles
        
    def _drag_component(self, pos: Tuple[int, int]):
        """Drag the selected component"""
        comp = self.components[self.selected_component]
        if not comp.draggable:
            return
            
        new_x = pos[0] - self.drag_offset[0]
        new_y = pos[1] - self.drag_offset[1]
        
        # Apply grid snapping
        if comp.snap_to_grid:
            new_x = round(new_x / self.grid_size) * self.grid_size
            new_y = round(new_y / self.grid_size) * self.grid_size
            
        # Keep within screen bounds (assuming 1600x900)
        new_x = max(0, min(1600 - comp.rect.width, new_x))
        new_y = max(0, min(900 - comp.rect.height, new_y))
        
        comp.rect.x = new_x
        comp.rect.y = new_y
        
    def _resize_component(self, pos: Tuple[int, int]):
        """Resize the selected component"""
        comp = self.components[self.selected_component]
        if not comp.resizable:
            return
            
        handle = self.resize_handle
        old_rect = comp.rect.copy()
        
        # Apply grid snapping to mouse position
        if comp.snap_to_grid:
            pos = (round(pos[0] / self.grid_size) * self.grid_size,
                   round(pos[1] / self.grid_size) * self.grid_size)
        
        # Resize based on handle
        if 'left' in handle:
            new_width = old_rect.right - pos[0]
            if new_width >= comp.min_width and new_width <= comp.max_width:
                comp.rect.width = new_width
                comp.rect.x = pos[0]
                
        if 'right' in handle:
            new_width = pos[0] - old_rect.left
            if new_width >= comp.min_width and new_width <= comp.max_width:
                comp.rect.width = new_width
                
        if 'top' in handle:
            new_height = old_rect.bottom - pos[1]
            if new_height >= comp.min_height and new_height <= comp.max_height:
                comp.rect.height = new_height
                comp.rect.y = pos[1]
                
        if 'bottom' in handle:
            new_height = pos[1] - old_rect.top
            if new_height >= comp.min_height and new_height <= comp.max_height:
                comp.rect.height = new_height
                
    def _reset_component(self):
        """Reset component to default size/position"""
        # This would need default values stored somewhere
        print(f"Reset {self.selected_component} (not implemented - would need defaults)")
        
    def render_edit_overlay(self, screen: pygame.Surface):
        """Render the layout editor overlay"""
        if not self.edit_mode:
            return
            
        # Update notifications
        self.update_notifications()
            
        # Draw grid
        self._draw_grid(screen)
        
        # Draw component outlines and handles
        for name, comp in self.components.items():
            is_selected = (name == self.selected_component)
            self._draw_component_outline(screen, comp, is_selected)
            
        # Draw info panel
        self._draw_info_panel(screen)
        
        # Draw notification
        self._draw_notification(screen)
        
    def _draw_grid(self, screen: pygame.Surface):
        """Draw grid overlay"""
        width, height = screen.get_size()
        
        # Vertical lines
        for x in range(0, width, self.grid_size):
            pygame.draw.line(screen, self.grid_color, (x, 0), (x, height))
            
        # Horizontal lines
        for y in range(0, height, self.grid_size):
            pygame.draw.line(screen, self.grid_color, (0, y), (width, y))
            
    def _draw_component_outline(self, screen: pygame.Surface, comp: ComponentInfo, is_selected: bool):
        """Draw component outline and resize handles"""
        if is_selected:
            color = self.selection_color  # Bright cyan
            thickness = 4  # Much thicker for selected
            # Draw a subtle background overlay - much more transparent for waveforms
            if 'waveform' in comp.name.lower():
                # For waveforms, use minimal transparency to not block the waveform
                overlay = pygame.Surface((comp.rect.width, comp.rect.height))
                overlay.set_alpha(5)  # Very transparent
                overlay.fill((0, 255, 255))  # Cyan
                screen.blit(overlay, (comp.rect.x, comp.rect.y))
            else:
                # For other components, use normal transparency
                overlay = pygame.Surface((comp.rect.width, comp.rect.height))
                overlay.set_alpha(30)  # Semi-transparent
                overlay.fill((0, 255, 255))  # Cyan
                screen.blit(overlay, (comp.rect.x, comp.rect.y))
        else:
            color = (150, 150, 150)  # Brighter gray for unselected
            thickness = 2  # Thicker than before
        
        # Draw outline
        pygame.draw.rect(screen, color, comp.rect, thickness)
        
        # Draw resize handles for selected component
        if is_selected and comp.resizable:
            handles = self._get_resize_handle_rects(comp.rect)
            for handle_rect in handles.values():
                # Draw larger, more visible handles
                pygame.draw.rect(screen, self.handle_color, handle_rect)
                pygame.draw.rect(screen, (0, 0, 0), handle_rect, 1)  # Black border
                
        # Draw component name with background for better visibility
        font = pygame.font.Font(None, 24)
        text = font.render(comp.name, True, (255, 255, 255))  # White text
        text_rect = text.get_rect()
        # Draw black background for text
        bg_rect = pygame.Rect(comp.rect.x, comp.rect.y - 25, text_rect.width + 4, text_rect.height + 2)
        pygame.draw.rect(screen, (0, 0, 0), bg_rect)
        screen.blit(text, (comp.rect.x + 2, comp.rect.y - 23))
        
    def _draw_info_panel(self, screen: pygame.Surface):
        """Draw information panel"""
        font = pygame.font.Font(None, 24)
        y_offset = 10
        
        info_lines = [
            "LAYOUT EDITOR MODE",
            f"Current Preset: {self.current_preset}",
            "",
            "Left Click: Select/Drag",
            "Drag handles: Resize",
            "G: Toggle grid snap",
            "",
            "LAYOUT PRESETS:",
            "1-9: Load preset",
            "Shift+1-9: Save preset",
            "Ctrl+S: Save current preset",
            "Ctrl+L: Load current preset",
            "Delete: Reset component",
            "L: Exit edit mode"
        ]
        
        if self.selected_component:
            comp = self.components[self.selected_component]
            info_lines.extend([
                "",
                f"Selected: {comp.name}",
                f"Position: ({comp.rect.x}, {comp.rect.y})",
                f"Size: {comp.rect.width}x{comp.rect.height}",
                f"Grid snap: {'ON' if comp.snap_to_grid else 'OFF'}"
            ])
            
        for line in info_lines:
            text = font.render(line, True, self.selection_color)
            screen.blit(text, (10, y_offset))
            y_offset += 25
    
    def _draw_notification(self, screen: pygame.Surface):
        """Draw notification message"""
        if not self.notification_text:
            return
            
        # Create notification background
        font = pygame.font.Font(None, 32)
        text_surface = font.render(self.notification_text, True, self.notification_color)
        text_rect = text_surface.get_rect()
        
        # Center the notification at the top of the screen
        screen_width = screen.get_width()
        notification_x = (screen_width - text_rect.width) // 2
        notification_y = 50
        
        # Draw background rectangle
        bg_rect = pygame.Rect(
            notification_x - 20, notification_y - 10,
            text_rect.width + 40, text_rect.height + 20
        )
        pygame.draw.rect(screen, (0, 0, 0, 180), bg_rect)  # Semi-transparent black
        pygame.draw.rect(screen, self.notification_color, bg_rect, 2)  # Green border
        
        # Draw text
        screen.blit(text_surface, (notification_x, notification_y))
            
    def save_layout(self):
        """Save current layout to file"""
        layout_data = {}
        for name, comp in self.components.items():
            layout_data[name] = {
                'x': comp.rect.x,
                'y': comp.rect.y,
                'width': comp.rect.width,
                'height': comp.rect.height,
                'snap_to_grid': comp.snap_to_grid
            }
            
        try:
            with open(self.layout_file, 'w') as f:
                json.dump(layout_data, f, indent=2)
            print(f"Layout saved to {self.layout_file}")
        except Exception as e:
            print(f"Error saving layout: {e}")
    
    def save_layout_preset(self, preset_num: int):
        """Save current layout to numbered preset (1-9)"""
        if not 1 <= preset_num <= self.max_presets:
            print(f"Invalid preset number {preset_num}. Use 1-{self.max_presets}")
            return
            
        preset_file = f"layout_preset_{preset_num}.json"
        layout_data = {}
        for name, comp in self.components.items():
            layout_data[name] = {
                'x': comp.rect.x,
                'y': comp.rect.y,
                'width': comp.rect.width,
                'height': comp.rect.height,
                'snap_to_grid': comp.snap_to_grid
            }
            
        try:
            with open(preset_file, 'w') as f:
                json.dump(layout_data, f, indent=2)
            # Success - notification will be shown by caller
        except Exception as e:
            self.show_notification(f"Error saving preset {preset_num}: {e}")
            print(f"Error saving layout preset {preset_num}: {e}")
    
    def load_layout_preset(self, preset_num: int):
        """Load layout from numbered preset (1-9)"""
        if not 1 <= preset_num <= self.max_presets:
            print(f"Invalid preset number {preset_num}. Use 1-{self.max_presets}")
            return False
            
        preset_file = f"layout_preset_{preset_num}.json"
        if not os.path.exists(preset_file):
            print(f"Layout preset {preset_num} not found ({preset_file})")
            return False
            
        try:
            with open(preset_file, 'r') as f:
                layout_data = json.load(f)
                
            for name, data in layout_data.items():
                if name in self.components:
                    comp = self.components[name]
                    comp.rect.x = data['x']
                    comp.rect.y = data['y']
                    comp.rect.width = data['width']
                    comp.rect.height = data['height']
                    if 'snap_to_grid' in data:
                        comp.snap_to_grid = data['snap_to_grid']
                        
            # Success - notification will be shown by caller
            return True
        except Exception as e:
            self.show_notification(f"Error loading preset {preset_num}: {e}")
            print(f"Error loading layout preset {preset_num}: {e}")
            return False
            
    def load_layout(self):
        """Load layout from file"""
        if not os.path.exists(self.layout_file):
            print(f"Layout file {self.layout_file} not found - using default layout")
            return
            
        try:
            with open(self.layout_file, 'r') as f:
                layout_data = json.load(f)
                
            for name, data in layout_data.items():
                if name in self.components:
                    comp = self.components[name]
                    comp.rect.x = data['x']
                    comp.rect.y = data['y']
                    comp.rect.width = data['width']
                    comp.rect.height = data['height']
                    comp.snap_to_grid = data.get('snap_to_grid', True)
                    
            print(f"Layout loaded from {self.layout_file}")
        except Exception as e:
            print(f"Error loading layout: {e} - using default layout")
            
    def get_component_rect(self, name: str) -> Optional[pygame.Rect]:
        """Get current rect for a component"""
        if name in self.components:
            return self.components[name].rect.copy()
        return None
        
    def update_component_rect(self, name: str, rect: pygame.Rect):
        """Update rect for a component"""
        if name in self.components:
            self.components[name].rect = rect.copy()