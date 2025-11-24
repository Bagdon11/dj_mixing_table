"""
Grid System for Visual Layout Positioning
Provides a toggleable grid overlay with numbered cells for easy component placement
"""

import pygame
from typing import Tuple, Dict, List

class GridSystem:
    """Visual grid system for positioning components"""
    
    def __init__(self, width: int, height: int, grid_size: int = 50):
        """
        Initialize grid system
        
        Args:
            width: Screen width
            height: Screen height  
            grid_size: Size of each grid cell in pixels
        """
        self.width = width
        self.height = height
        self.grid_size = grid_size
        self.visible = False
        
        # Calculate grid dimensions
        self.cols = width // grid_size
        self.rows = height // grid_size
        
        # Colors for grid display
        self.grid_color = (0, 255, 255, 100)  # Cyan with transparency
        self.text_color = (255, 255, 255)      # White text
        self.highlight_color = (255, 0, 255)   # Magenta for highlights
        
        # Font for grid numbers
        pygame.font.init()
        self.font = pygame.font.Font(None, 20)
        self.small_font = pygame.font.Font(None, 16)
        
        print(f"Grid System: {self.cols}x{self.rows} grid ({self.cols * self.rows} cells)")
        print(f"Grid coordinates: (0,0) to ({self.cols-1},{self.rows-1})")
        print(f"Press G to toggle grid overlay")
    
    def toggle_visibility(self):
        """Toggle grid visibility on/off"""
        self.visible = not self.visible
        status = "ON" if self.visible else "OFF"
        print(f"Grid overlay: {status}")
        
        if self.visible:
            print(f"Grid shows {self.cols}x{self.rows} cells")
            print("Coordinates format: (col, row) starting from (0,0) top-left")
    
    def get_cell_rect(self, col: int, row: int) -> pygame.Rect:
        """Get the rectangle for a specific grid cell"""
        x = col * self.grid_size
        y = row * self.grid_size
        return pygame.Rect(x, y, self.grid_size, self.grid_size)
    
    def get_region_rect(self, start_col: int, start_row: int, width_cells: int, height_cells: int) -> pygame.Rect:
        """Get rectangle for a region spanning multiple cells"""
        x = start_col * self.grid_size
        y = start_row * self.grid_size
        width = width_cells * self.grid_size
        height = height_cells * self.grid_size
        return pygame.Rect(x, y, width, height)
    
    def cell_from_pixel(self, x: int, y: int) -> Tuple[int, int]:
        """Convert pixel coordinates to grid cell coordinates"""
        col = x // self.grid_size
        row = y // self.grid_size
        return (col, row)
    
    def pixel_from_cell(self, col: int, row: int) -> Tuple[int, int]:
        """Convert grid cell coordinates to pixel coordinates (top-left of cell)"""
        x = col * self.grid_size
        y = row * self.grid_size
        return (x, y)
    
    def render(self, screen: pygame.Surface):
        """Render the grid overlay if visible"""
        if not self.visible:
            return
        
        # Create transparent surface for grid
        grid_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Draw vertical lines
        for col in range(self.cols + 1):
            x = col * self.grid_size
            pygame.draw.line(grid_surface, self.grid_color, (x, 0), (x, self.height), 1)
        
        # Draw horizontal lines  
        for row in range(self.rows + 1):
            y = row * self.grid_size
            pygame.draw.line(grid_surface, self.grid_color, (0, y), (self.width, y), 1)
        
        # Draw cell numbers
        for row in range(self.rows):
            for col in range(self.cols):
                x = col * self.grid_size + 2
                y = row * self.grid_size + 2
                
                # Cell coordinate text
                coord_text = f"{col},{row}"
                text_surface = self.small_font.render(coord_text, True, self.text_color)
                grid_surface.blit(text_surface, (x, y))
                
                # Cell number (linear index) - bottom right of cell
                cell_number = row * self.cols + col
                number_text = str(cell_number)
                number_surface = self.small_font.render(number_text, True, self.highlight_color)
                number_x = x + self.grid_size - number_surface.get_width() - 4
                number_y = y + self.grid_size - number_surface.get_height() - 4
                grid_surface.blit(number_surface, (number_x, number_y))
        
        # Draw grid info in top-left corner
        info_lines = [
            f"Grid: {self.cols}x{self.rows} ({self.grid_size}px cells)",
            f"Coordinates: (col,row) from (0,0) to ({self.cols-1},{self.rows-1})",
            f"Cell numbers: 0 to {self.cols * self.rows - 1}",
            "Press G to toggle grid"
        ]
        
        info_bg = pygame.Surface((400, 80), pygame.SRCALPHA)
        info_bg.fill((0, 0, 0, 180))  # Semi-transparent black background
        grid_surface.blit(info_bg, (10, 10))
        
        for i, line in enumerate(info_lines):
            text_surface = self.font.render(line, True, self.text_color)
            grid_surface.blit(text_surface, (15, 15 + i * 18))
        
        # Blit grid to main screen
        screen.blit(grid_surface, (0, 0))
    
    def get_layout_description(self) -> str:
        """Get a description of the current layout for reference"""
        return f"""
GRID LAYOUT REFERENCE:
- Grid Size: {self.cols} columns × {self.rows} rows
- Cell Size: {self.grid_size}×{self.grid_size} pixels
- Total Cells: {self.cols * self.rows}
- Coordinate Format: (column, row) starting from (0,0) at top-left
- Cell Numbers: 0 to {self.cols * self.rows - 1} (left-to-right, top-to-bottom)

USAGE:
- Press 'G' to toggle grid overlay
- Each cell shows: coordinate (col,row) and cell number
- Specify regions like: "Place crossfader at (15,14) spanning 2×3 cells"
- Or use cell numbers: "Place crossfader at cell 285"
"""

class GridLayoutManager:
    """Manager for positioning components using the grid system"""
    
    def __init__(self, grid_system: GridSystem):
        self.grid = grid_system
        self.components = {}  # Track component positions
    
    def place_component(self, name: str, col: int, row: int, width_cells: int = 1, height_cells: int = 1) -> pygame.Rect:
        """Place a component at specific grid coordinates"""
        rect = self.grid.get_region_rect(col, row, width_cells, height_cells)
        self.components[name] = {
            'rect': rect,
            'grid_pos': (col, row),
            'grid_size': (width_cells, height_cells)
        }
        return rect
    
    def get_component_info(self, name: str) -> Dict:
        """Get information about a placed component"""
        return self.components.get(name, None)
    
    def list_components(self):
        """Print all placed components"""
        print("\nCURRENT COMPONENT LAYOUT:")
        for name, info in self.components.items():
            col, row = info['grid_pos']
            w, h = info['grid_size']
            rect = info['rect']
            print(f"  {name:15}: Grid({col:2},{row:2}) Size({w}×{h}) Pixels({rect.x},{rect.y},{rect.width}×{rect.height})")