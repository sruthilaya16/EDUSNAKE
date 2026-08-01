"""
Toggle switch UI component for settings
"""

import pygame

class Toggle:
    def __init__(self, x, y, width, height, initial=False, label=""):
        self.rect = pygame.Rect(x, y, width, height)
        self.active = initial
        self.label = label
        self.hover = False
        
        # Colors
        self.on_color = (100, 255, 100)
        self.off_color = (100, 100, 100)
        self.handle_color = (255, 255, 255)
        self.text_color = (200, 200, 200)
        self.hover_color = (150, 150, 150)
        
        # Font
        self.font = pygame.font.Font(None, 20)
        
        # Handle
        self.handle_size = height - 4
        self.handle_x = self.rect.x + self.rect.width - self.handle_size - 2 if self.active else self.rect.x + 2
    
    def handle_event(self, event):
        """Handle mouse events"""
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.rect.collidepoint(event.pos):
                self.active = not self.active
                self.handle_x = self.rect.x + self.rect.width - self.handle_size - 2 if self.active else self.rect.x + 2
    
    def update(self):
        """Update handle position with smooth animation"""
        target_x = self.rect.x + self.rect.width - self.handle_size - 2 if self.active else self.rect.x + 2
        # Smooth movement
        self.handle_x += (target_x - self.handle_x) * 0.3
    
    def draw(self, surface):
        """Draw the toggle switch"""
        # Draw background
        bg_color = self.on_color if self.active else self.off_color
        if self.hover:
            bg_color = tuple(min(c + 30, 255) for c in bg_color)
        
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=self.rect.height // 2)
        
        # Draw handle
        handle_rect = pygame.Rect(
            int(self.handle_x),
            self.rect.y + 2,
            self.handle_size,
            self.handle_size
        )
        pygame.draw.rect(surface, self.handle_color, handle_rect, border_radius=handle_rect.height // 2)
        
        # Draw label
        if self.label:
            label_text = self.font.render(self.label, True, self.text_color)
            surface.blit(label_text, (self.rect.x - 150, self.rect.y + 5))
            
            # Draw status
            status = "ON" if self.active else "OFF"
            status_color = self.on_color if self.active else (150, 150, 150)
            status_text = self.font.render(status, True, status_color)
            surface.blit(status_text, (self.rect.x + self.rect.width + 10, self.rect.y + 5))