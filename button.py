"""
Button UI component
"""

import pygame
import constants

class Button:
    def __init__(self, x, y, width, height, text, 
                 action=None, font_size=32, color=None, hover_color=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.font = pygame.font.SysFont(None, font_size)
        self.is_hovered = False
        self.is_clicked = False
        
        # Colors - use custom if provided, otherwise defaults
        if color:
            self.normal_color = color
        else:
            self.normal_color = constants.COLORS["BUTTON"]
            
        if hover_color:
            self.hover_color = hover_color
        else:
            self.hover_color = constants.COLORS["BUTTON_HOVER"]
            
        self.text_color = constants.COLORS["BUTTON_TEXT"]
        self.current_color = self.normal_color
    
    def handle_event(self, event):
        """Handle mouse events"""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
            self.current_color = self.hover_color if self.is_hovered else self.normal_color
            
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.is_hovered:
                self.is_clicked = True
                
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and self.is_clicked and self.is_hovered:
                if self.action:
                    self.action()
            self.is_clicked = False
    
    def update(self):
        pass
    
    def draw(self, surface):
        """Draw button"""
        # Draw button body
        pygame.draw.rect(surface, self.current_color, self.rect, 
                        border_radius=10)
        
        # Draw border if hovered
        if self.is_hovered:
            pygame.draw.rect(surface, constants.COLORS["SECONDARY"], 
                           self.rect, 3, border_radius=10)
        
        # Draw text
        text_surf = self.font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)