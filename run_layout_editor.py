#!/usr/bin/env python3
"""
Standalone Layout Editor for DJ Mixing Table
Run this to adjust component positions and save layouts
"""

import pygame
import json
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils.layout_editor import LayoutEditor
from utils.cyberpunk_theme import CyberpunkTheme

def main():
    pygame.init()
    
    # Load config for screen dimensions
    config_path = "config.json"
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            config = json.load(f)
        width = config.get('width', 1920)
        height = config.get('height', 1080)
    else:
        width, height = 1920, 1080
    
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("DJ Mixing Table - Layout Editor")
    
    clock = pygame.time.Clock()
    theme = CyberpunkTheme()
    editor = LayoutEditor()
    
    # Enable edit mode automatically
    editor.edit_mode = True
    
    # Load the current layout from main_window.py or use default
    # For now, create a sample layout with the components
    from gui.main_window import MainWindow
    
    # Create a temporary main window instance just to get regions
    temp_window = MainWindow(config_path)
    regions = temp_window._create_layout(width, height)
    
    # Register all components with the editor
    for name, rect in regions.items():
        editor.register_component(name, rect.copy())
    
    # Main loop
    running = True
    notification_timer = 0
    
    print("\n=== LAYOUT EDITOR ===")
    print("Controls:")
    print("  - Drag components to move them")
    print("  - Drag corners/edges to resize")
    print("  - S: Save current layout")
    print("  - L: Load saved layout")
    print("  - R: Reset to default layout")
    print("  - G: Toggle grid snapping")
    print("  - ESC: Exit editor")
    print("=====================\n")
    
    while running:
        dt = clock.tick(60) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_s:
                    editor.save_layout()
                    notification_timer = 2.0
                    print("Layout saved!")
                elif event.key == pygame.K_l:
                    editor.load_layout()
                    notification_timer = 2.0
                    print("Layout loaded!")
                elif event.key == pygame.K_r:
                    # Reload default layout
                    for name, rect in regions.items():
                        if name in editor.components:
                            editor.components[name].rect = rect.copy()
                    notification_timer = 2.0
                    print("Layout reset to default!")
                elif event.key == pygame.K_g:
                    editor.components[list(editor.components.keys())[0]].snap_to_grid = \
                        not editor.components[list(editor.components.keys())[0]].snap_to_grid
                    notification_timer = 2.0
                    snap_status = "ON" if editor.components[list(editor.components.keys())[0]].snap_to_grid else "OFF"
                    print(f"Grid snapping: {snap_status}")
            
            # Pass events to editor
            editor.handle_event(event)
        
        # Update
        if notification_timer > 0:
            notification_timer -= dt
        
        # Draw
        screen.fill(theme.BACKGROUND)
        
        # Draw grid
        if editor.components and list(editor.components.values())[0].snap_to_grid:
            grid_color = (30, 30, 40)
            for x in range(0, width, editor.grid_size):
                pygame.draw.line(screen, grid_color, (x, 0), (x, height))
            for y in range(0, height, editor.grid_size):
                pygame.draw.line(screen, grid_color, (0, y), (width, y))
        
        # Draw all components
        for name, comp in editor.components.items():
            # Draw component rect
            color = theme.ACCENT if editor.selected_component == name else theme.PRIMARY
            pygame.draw.rect(screen, color, comp.rect, 2)
            
            # Draw label
            font = pygame.font.Font(None, 24)
            text = font.render(name, True, theme.TEXT)
            text_rect = text.get_rect(center=comp.rect.center)
            screen.blit(text, text_rect)
            
            # Draw resize handles if selected
            if editor.selected_component == name and comp.resizable:
                handle_size = 10
                handles = [
                    comp.rect.topleft,
                    (comp.rect.right, comp.rect.top),
                    comp.rect.bottomright,
                    (comp.rect.left, comp.rect.bottom)
                ]
                for handle_pos in handles:
                    handle_rect = pygame.Rect(
                        handle_pos[0] - handle_size // 2,
                        handle_pos[1] - handle_size // 2,
                        handle_size, handle_size
                    )
                    pygame.draw.rect(screen, theme.ACCENT, handle_rect)
        
        # Draw instructions
        font = pygame.font.Font(None, 20)
        instructions = [
            "LAYOUT EDITOR MODE",
            "Drag to move | Drag corners to resize",
            "S: Save | L: Load | R: Reset | G: Grid | ESC: Exit"
        ]
        y_offset = 10
        for instruction in instructions:
            text = font.render(instruction, True, theme.TEXT)
            screen.blit(text, (10, y_offset))
            y_offset += 25
        
        # Draw notification
        if notification_timer > 0:
            notif_font = pygame.font.Font(None, 36)
            if editor.notification_text:
                notif_text = notif_font.render(editor.notification_text, True, theme.ACCENT)
            else:
                notif_text = notif_font.render("Action completed!", True, theme.ACCENT)
            notif_rect = notif_text.get_rect(center=(width // 2, 50))
            pygame.draw.rect(screen, (0, 0, 0), notif_rect.inflate(20, 10))
            screen.blit(notif_text, notif_rect)
        
        pygame.display.flip()
    
    pygame.quit()
    print("\nLayout editor closed.")

if __name__ == "__main__":
    main()
