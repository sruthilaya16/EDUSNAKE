"""
Slider UI component for settings
"""

import pygame

class Slider:
    def __init__(self, x, y, width, height, min_val=0, max_val=100, 
                 initial_val=50, label=""):
        self.rect = pygame.Rect(x, y, width, height)
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.label = label
        self.dragging = False
        
        # Colors
        self.bg_color = (60, 60, 80)
        self.fill_color = (100, 150, 255)
        self.handle_color = (255, 255, 255)
        self.text_color = (200, 200, 200)
        
        # Font
        self.font = pygame.font.Font(None, 20)
        
        # Handle
        self.handle_radius = height + 5
        self.handle_x = self.get_handle_position()
        self.handle_rect = pygame.Rect(
            self.handle_x - self.handle_radius // 2,
            y - 5,
            self.handle_radius,
            height + 10
        )
    
    def get_handle_position(self):
        """Calculate handle position based on current value"""
        value_range = self.max_val - self.min_val
        value_percent = (self.value - self.min_val) / value_range
        return self.rect.x + int(value_percent * self.rect.width)
    
    def handle_event(self, event):
        """Handle mouse events"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.handle_rect.collidepoint(event.pos):
                self.dragging = True
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.dragging = False
        
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging:
                # Constrain to slider bounds
                new_x = max(self.rect.x, min(event.pos[0], self.rect.x + self.rect.width))
                self.handle_x = new_x
                
                # Calculate new value
                value_range = self.max_val - self.min_val
                value_percent = (new_x - self.rect.x) / self.rect.width
                self.value = self.min_val + int(value_percent * value_range)
    
    def update(self):
        """Update handle position"""
        self.handle_x = self.get_handle_position()
        self.handle_rect.x = self.handle_x - self.handle_radius // 2
    
    def draw(self, surface):
        """Draw the slider"""
        # Draw label
        if self.label:
            label_text = self.font.render(self.label, True, self.text_color)
            surface.blit(label_text, (self.rect.x, self.rect.y - 25))
        
        # Draw background bar
        pygame.draw.rect(surface, self.bg_color, self.rect, border_radius=5)
        
        # Draw filled portion
        fill_width = self.handle_x - self.rect.x
        if fill_width > 0:
            fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_width, self.rect.height)
            pygame.draw.rect(surface, self.fill_color, fill_rect, border_radius=5)
        
        # Draw handle
        pygame.draw.circle(surface, self.handle_color, 
                          (self.handle_x, self.rect.centery), 
                          self.handle_radius // 2)
        
        # Draw value
        value_text = self.font.render(str(self.value), True, self.text_color)
        surface.blit(value_text, (self.rect.x + self.rect.width + 10, self.rect.y - 3))