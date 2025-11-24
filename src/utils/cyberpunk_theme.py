"""
Ultra-Modern Cyberpunk 2025 Theme - Next-generation visual styling
Holographic effects, dynamic gradients, and cutting-edge aesthetics
"""

import pygame
import math

class CyberpunkTheme:
    # Ultra-modern color palette
    BACKGROUND = (4, 6, 12)  # Deep space black
    PANEL_BG = (8, 12, 20)  # Rich dark panel background
    
    # Text rendering mode - can be toggled for readability vs visual appeal
    TEXT_RENDER_MODE = 'crisp'  # 'crisp', 'glow', or 'holo'
    
    # Next-gen neon colors with enhanced vibrancy
    NEON_CYAN = (0, 255, 255)
    NEON_ELECTRIC_BLUE = (20, 200, 255)
    NEON_BLUE = (0, 150, 255)  # Added for compatibility
    NEON_MAGENTA = (255, 0, 200)
    NEON_PINK = (255, 60, 180)
    NEON_GREEN = (0, 255, 150)
    NEON_LIME = (150, 255, 0)
    NEON_ORANGE = (255, 120, 0)
    NEON_GOLD = (255, 200, 0)
    NEON_YELLOW = (255, 255, 0)  # Added for compatibility
    NEON_PURPLE = (180, 0, 255)
    NEON_VIOLET = (150, 50, 255)
    NEON_RED = (255, 30, 60)
    NEON_WHITE = (255, 255, 255)
    
    # Holographic color variations
    HOLO_CYAN = (0, 220, 255, 180)
    HOLO_MAGENTA = (255, 0, 200, 180)
    HOLO_GREEN = (0, 255, 150, 180)
    
    # Waveform colors with enhanced vibrancy
    WAVEFORM_1 = NEON_ELECTRIC_BLUE
    WAVEFORM_2 = NEON_MAGENTA
    WAVEFORM_BG = (2, 4, 8)
    
    # Ultra-modern UI elements
    BUTTON_IDLE = (15, 20, 35, 200)
    BUTTON_HOVER = (30, 45, 80, 220)
    BUTTON_ACTIVE = (0, 255, 150, 255)
    
    # Enhanced text colors
    TEXT_PRIMARY = (240, 245, 255)
    TEXT_SECONDARY = (180, 190, 220)
    TEXT_ACCENT = NEON_ELECTRIC_BLUE
    TEXT_GLOW = (200, 220, 255)
    
    # Advanced EQ colors
    EQ_KNOB_BASE = (20, 25, 45)
    EQ_KNOB_GLOW = NEON_PURPLE
    EQ_KNOB_ACTIVE = NEON_CYAN
    
    # Modern volume controls
    VOLUME_BG = (10, 15, 25)
    VOLUME_FILL = NEON_GREEN
    VOLUME_HANDLE = NEON_CYAN
    VOLUME_GLOW = HOLO_GREEN
    
    # Grid and structural elements
    GRID_LINE = (25, 35, 60, 120)
    ACCENT_LINE = NEON_CYAN
    BORDER_GLOW = HOLO_CYAN
    
    def __getitem__(self, key):
        """Enhanced backward compatibility with dictionary access"""
        color_map = {
            'background': self.BACKGROUND,
            'panel': self.PANEL_BG,
            'border': self.GRID_LINE[:3],  # Remove alpha for compatibility
            'text': self.TEXT_PRIMARY,
            'accent': self.NEON_CYAN,
            'red': self.NEON_RED,
            'green': self.NEON_GREEN,
            'yellow': self.NEON_GOLD,
            'blue': self.NEON_ELECTRIC_BLUE,
            'purple': self.NEON_PURPLE,
            'orange': self.NEON_ORANGE
        }
        return color_map.get(key, self.TEXT_PRIMARY)
    
    def get(self, key, default=None):
        """Enhanced dictionary-style get method with default value"""
        color_map = {
            'background': self.BACKGROUND,
            'panel': self.PANEL_BG,
            'border': self.GRID_LINE[:3],
            'text': self.TEXT_PRIMARY,
            'accent': self.NEON_CYAN,
            'red': self.NEON_RED,
            'green': self.NEON_GREEN,
            'yellow': self.NEON_GOLD,
            'blue': self.NEON_ELECTRIC_BLUE,
            'purple': self.NEON_PURPLE,
            'orange': self.NEON_ORANGE
        }
        return color_map.get(key, default if default is not None else self.TEXT_PRIMARY)
    
    @staticmethod
    def create_holographic_surface(width, height, base_color, intensity=4, shimmer=True):
        """Create ultra-modern holographic surface with shimmer effect"""
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        # Create multi-layer holographic effect
        for i in range(intensity):
            alpha = 200 // (i + 1)
            layer_color = (*base_color[:3], alpha)
            
            # Add shimmer effect
            if shimmer:
                shimmer_offset = int(math.sin(pygame.time.get_ticks() * 0.005 + i) * 2)
            else:
                shimmer_offset = 0
            
            # Create gradient layers
            for y in range(0, height, 2):
                gradient_alpha = alpha * (1 - y / height) * 0.7
                gradient_color = (*base_color[:3], int(gradient_alpha))
                pygame.draw.line(surface, gradient_color,
                               (i + shimmer_offset, y), 
                               (width - i + shimmer_offset, y), 1)
        
        return surface
    
    @staticmethod
    def create_ultra_glow_surface(width, height, color, intensity=5, pulse=False):
        """Create ultra-modern glow effect with optional pulsing"""
        surface = pygame.Surface((width + intensity * 4, height + intensity * 4), pygame.SRCALPHA)
        
        # Pulsing effect
        if pulse:
            pulse_factor = (math.sin(pygame.time.get_ticks() * 0.008) + 1) * 0.3 + 0.7
        else:
            pulse_factor = 1.0
        
        # Create multi-layer glow with gradient falloff
        for i in range(intensity, 0, -1):
            alpha = int((255 * (intensity - i) / intensity) * 0.4 * pulse_factor)
            glow_color = (*color[:3], alpha)
            
            # Create soft circular gradient
            center_x, center_y = surface.get_width() // 2, surface.get_height() // 2
            
            for angle in range(0, 360, 10):  # Smooth circular glow
                end_x = center_x + int((width // 2 + i * 2) * math.cos(math.radians(angle)))
                end_y = center_y + int((height // 2 + i * 2) * math.sin(math.radians(angle)))
                
                try:
                    pygame.gfxdraw.line(surface, center_x, center_y, end_x, end_y, glow_color[:3])
                except:
                    pass
        
        return surface
    
    @staticmethod
    def create_neon_text_ultra(font, text, color, glow_intensity=4, holographic=False):
        """Create ultra-modern neon text with crisp core and beautiful glow effects"""
        # Main text surface with sharp antialiasing
        text_surface = font.render(text, True, color)
        text_width, text_height = text_surface.get_size()
        
        # Create enhanced glow surface
        glow_surface = pygame.Surface((
            text_width + glow_intensity * 8,
            text_height + glow_intensity * 8
        ), pygame.SRCALPHA)
        
        # Multi-layer glow with different intensities (softer approach)
        for i in range(glow_intensity, 0, -1):
            alpha = int(80 * (glow_intensity - i) / glow_intensity)  # Reduced from 150 to 80
            
            # Holographic color shifting
            if holographic:
                time_shift = pygame.time.get_ticks() * 0.005
                hue_shift = (math.sin(time_shift + i * 0.5) + 1) * 30
                r = max(0, min(255, color[0] + int(hue_shift)))
                g = max(0, min(255, color[1] + int(hue_shift * 0.7)))
                b = max(0, min(255, color[2] + int(hue_shift * 1.3)))
                glow_color = (r, g, b, alpha)
            else:
                glow_color = (*color[:3], alpha)
            
            # Draw optimized glow layers (fewer offsets for better performance and clarity)
            for x_offset in range(-i, i + 1, 2):  # Step by 2 for less blur
                for y_offset in range(-i, i + 1, 2):
                    if x_offset != 0 or y_offset != 0:
                        glow_text = font.render(text, True, glow_color[:3])
                        glow_surface.blit(glow_text, 
                            (glow_intensity * 4 + x_offset, glow_intensity * 4 + y_offset))
        
        # Create ultra-crisp core text with enhanced contrast
        core_color = (255, 255, 255) if sum(color[:3]) < 400 else color  # Brighten dark colors
        core_text = font.render(text, True, core_color)
        
        # Blit crisp core text on top
        glow_surface.blit(core_text, (glow_intensity * 4, glow_intensity * 4))
        
        return glow_surface
    
    @staticmethod
    def create_crisp_neon_text(font, text, color, glow_intensity=2):
        """Create crisp readable text with NO glow for maximum readability"""
        # Just render plain text with the specified color - NO GLOW
        text_surface = font.render(text, True, color)
        return text_surface
    
    @classmethod
    def toggle_text_render_mode(cls):
        """Toggle between crisp and glow text rendering modes"""
        modes = ['crisp', 'glow', 'holo']
        current_index = modes.index(cls.TEXT_RENDER_MODE)
        cls.TEXT_RENDER_MODE = modes[(current_index + 1) % len(modes)]
        return cls.TEXT_RENDER_MODE
    
    @classmethod
    def set_text_render_mode(cls, mode):
        """Set specific text rendering mode"""
        if mode in ['crisp', 'glow', 'holo']:
            cls.TEXT_RENDER_MODE = mode
    
    @classmethod
    def get_text_render_mode(cls):
        """Get current text rendering mode"""
        return cls.TEXT_RENDER_MODE
    
    @classmethod
    def create_enhanced_neon_text(cls, font, text, color, style=None):
        """
        Create enhanced neon text with multiple rendering styles
        
        Args:
            font: Pygame font object
            text: Text to render
            color: Base color for the glow
            style: Rendering style (None uses class default, 'crisp', 'glow', 'holo')
        """
        # Use class default if no style specified
        render_style = style if style is not None else cls.TEXT_RENDER_MODE
        
        if render_style == 'crisp':
            return cls.create_crisp_neon_text(font, text, color, 1)
        elif render_style == 'glow':
            return cls.create_neon_text_ultra(font, text, color, 3, False)
        elif render_style == 'holo':
            return cls.create_neon_text_ultra(font, text, color, 4, True)
        else:
            # Default to crisp for readability
            return cls.create_crisp_neon_text(font, text, color, 1)
    
    @classmethod
    def create_auto_neon_text(cls, font, text, color, glow_intensity=None):
        """Automatically create neon text using current render mode"""
        return cls.create_enhanced_neon_text(font, text, color)
    
    @classmethod
    def create_rgb_outline_text(cls, font, text, core_color, glow_intensity=2):
        """Create text with purple EQ band outline and WHITE core for maximum readability"""
        import math
        
        # Main text surface with WHITE core for maximum readability
        text_surface = font.render(text, True, (255, 255, 255))  # Always white core
        text_width, text_height = text_surface.get_size()
        
        # Create surface for purple outline effect
        outline_surface = pygame.Surface((
            text_width + glow_intensity * 8,
            text_height + glow_intensity * 8
        ), pygame.SRCALPHA)
        
        # Use purple EQ band color for outline
        purple_color = cls.NEON_PURPLE  # (180, 0, 255)
        
        # Create multi-layer purple outline with depth
        for i in range(glow_intensity, 0, -1):
            alpha = int(120 * (glow_intensity - i) / glow_intensity)  # More visible purple
            
            # Create slightly different purple shades per layer for depth
            layer_brightness = 1.0 + (i * 0.2)  # Brighter outer layers
            layer_r = min(255, int(purple_color[0] * layer_brightness))
            layer_g = min(255, int(purple_color[1] * layer_brightness))
            layer_b = min(255, int(purple_color[2] * layer_brightness))
            
            layer_purple = (layer_r, layer_g, layer_b)
            
            # Draw purple outline layers
            for x_offset in range(-i, i + 1):
                for y_offset in range(-i, i + 1):
                    if x_offset != 0 or y_offset != 0:
                        outline_text = font.render(text, True, layer_purple)
                        outline_surface.blit(outline_text, 
                            (glow_intensity * 4 + x_offset, glow_intensity * 4 + y_offset))
        
        # Add a subtle inner purple glow for enhanced contrast
        inner_purple = (120, 0, 180)  # Darker purple for inner glow
        for x_offset in [-1, 0, 1]:
            for y_offset in [-1, 0, 1]:
                if x_offset != 0 or y_offset != 0:
                    inner_glow = font.render(text, True, inner_purple)
                    outline_surface.blit(inner_glow, 
                        (glow_intensity * 4 + x_offset, glow_intensity * 4 + y_offset))
        
        # Blit crisp WHITE core text on top for maximum readability
        outline_surface.blit(text_surface, (glow_intensity * 4, glow_intensity * 4))
        
        return outline_surface
    
    @staticmethod
    def draw_neon_rect(surface, rect, color, width=2, glow=True):
        """Backward compatibility wrapper for ultra-modern rect drawing"""
        CyberpunkTheme.draw_ultra_modern_rect(surface, rect, color, width, glow, gradient=False)
    
    @staticmethod
    def draw_neon_circle(surface, center, radius, color, width=2, glow=True):
        """Backward compatibility wrapper for ultra-modern circle drawing"""
        CyberpunkTheme.draw_ultra_modern_circle(surface, center, radius, color, width, glow, pulsing=False)
    
    @staticmethod
    def create_neon_text(font, text, color, glow_intensity=2):
        """Create text using current render mode for consistency"""
        return CyberpunkTheme.create_enhanced_neon_text(font, text, color)
    
    @staticmethod
    def create_glow_surface(width, height, color, intensity=3):
        """Backward compatibility wrapper for ultra-modern glow"""
        return CyberpunkTheme.create_ultra_glow_surface(width, height, color, intensity, pulse=False)
    
    @staticmethod
    def animate_color(base_color, time_ms, speed=1.0):
        """Backward compatibility wrapper for holographic color animation"""
        return CyberpunkTheme.animate_holographic_color(base_color, time_ms, speed, intensity=0.2)
    
    @staticmethod
    def draw_ultra_modern_rect(surface, rect, color, width=2, glow=True, gradient=False):
        """Draw ultra-modern rectangle with advanced effects"""
        if gradient:
            # Create gradient background
            gradient_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            for y in range(rect.height):
                alpha = int(100 * (1 - y / rect.height))
                gradient_color = (*color[:3], alpha)
                pygame.draw.line(gradient_surface, gradient_color,
                               (0, y), (rect.width, y))
            surface.blit(gradient_surface, rect)
        
        if glow:
            # Ultra-modern glow effect
            for i in range(5, 0, -1):
                alpha = int(60 * (5 - i) / 5)
                glow_color = (*color[:3], alpha)
                glow_rect = pygame.Rect(rect.x - i, rect.y - i, 
                                      rect.width + 2*i, rect.height + 2*i)
                try:
                    pygame.draw.rect(surface, glow_color[:3], glow_rect, width + i)
                except:
                    pygame.draw.rect(surface, color, glow_rect, width)
        
        # Main rectangle with enhanced anti-aliasing
        try:
            pygame.gfxdraw.rectangle(surface, rect, color)
            if width > 1:
                for w in range(width):
                    border_rect = pygame.Rect(rect.x - w, rect.y - w,
                                            rect.width + 2*w, rect.height + 2*w)
                    pygame.gfxdraw.rectangle(surface, border_rect, color)
        except:
            pygame.draw.rect(surface, color, rect, width)
    
    @staticmethod
    def draw_ultra_modern_circle(surface, center, radius, color, width=2, glow=True, pulsing=False):
        """Draw ultra-modern circle with advanced effects"""
        if pulsing:
            pulse_factor = (math.sin(pygame.time.get_ticks() * 0.01) + 1) * 0.2 + 0.8
            radius = int(radius * pulse_factor)
        
        if glow:
            # Multi-layer glow effect
            for i in range(6, 0, -1):
                alpha = int(80 * (6 - i) / 6)
                glow_color = (*color[:3], alpha)
                try:
                    pygame.gfxdraw.filled_circle(surface, center[0], center[1], 
                                               radius + i * 2, glow_color[:3])
                except:
                    pygame.draw.circle(surface, glow_color[:3], center, radius + i * 2)
        
        # Main circle with anti-aliasing
        try:
            pygame.gfxdraw.aacircle(surface, center[0], center[1], radius, color)
            if width > 1:
                pygame.gfxdraw.filled_circle(surface, center[0], center[1], radius, color)
        except:
            pygame.draw.circle(surface, color, center, radius, width)
    
    @staticmethod
    def create_grid_pattern(width, height, grid_size=25):
        """Create ultra-modern grid pattern (backward compatibility)"""
        return CyberpunkTheme.create_holographic_grid_pattern(width, height, grid_size)
    
    @staticmethod
    def create_holographic_grid_pattern(width, height, grid_size=25):
        """Create ultra-modern holographic grid pattern"""
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        time_factor = pygame.time.get_ticks() * 0.003
        
        # Draw enhanced grid with holographic effect
        for x in range(0, width, grid_size):
            alpha = int(40 + 20 * math.sin(time_factor + x * 0.01))
            grid_color = (0, 150 + int(50 * math.sin(time_factor)), 255, alpha)
            pygame.draw.line(surface, grid_color[:3], (x, 0), (x, height), 1)
        
        for y in range(0, height, grid_size):
            alpha = int(40 + 20 * math.cos(time_factor + y * 0.01))
            grid_color = (0, 150 + int(50 * math.cos(time_factor)), 255, alpha)
            pygame.draw.line(surface, grid_color[:3], (0, y), (width, y), 1)
        
        return surface
    
    @staticmethod
    def animate_holographic_color(base_color, time_ms, speed=1.0, intensity=0.3):
        """Animate colors with holographic shifting effect"""
        time_factor = time_ms * speed * 0.003
        
        # Create color shifts in RGB space
        r_shift = int(intensity * 100 * math.sin(time_factor))
        g_shift = int(intensity * 100 * math.sin(time_factor + 2.094))  # 120 degrees
        b_shift = int(intensity * 100 * math.sin(time_factor + 4.188))  # 240 degrees
        
        # Apply shifts while keeping colors in valid range
        new_r = max(0, min(255, base_color[0] + r_shift))
        new_g = max(0, min(255, base_color[1] + g_shift))
        new_b = max(0, min(255, base_color[2] + b_shift))
        
        return (new_r, new_g, new_b)
    
    @staticmethod
    def create_ultra_modern_gradient(width, height, color1, color2, direction='vertical', steps=256):
        """Create ultra-smooth gradient with enhanced blending"""
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        if direction == 'vertical':
            for y in range(height):
                ratio = y / height
                r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
                g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
                b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
                
                # Add subtle noise for ultra-modern texture
                noise = int((math.sin(y * 0.1) + math.cos(y * 0.07)) * 2)
                r = max(0, min(255, r + noise))
                g = max(0, min(255, g + noise))
                b = max(0, min(255, b + noise))
                
                pygame.draw.line(surface, (r, g, b), (0, y), (width, y))
        else:  # horizontal
            for x in range(width):
                ratio = x / width
                r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
                g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
                b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
                
                # Add subtle noise
                noise = int((math.sin(x * 0.1) + math.cos(x * 0.07)) * 2)
                r = max(0, min(255, r + noise))
                g = max(0, min(255, g + noise))
                b = max(0, min(255, b + noise))
                
                pygame.draw.line(surface, (r, g, b), (x, 0), (x, height))
        
        return surface