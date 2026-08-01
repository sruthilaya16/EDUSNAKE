"""
Educational Code Theme Background - CLEAN VERSION
"""

import pygame
import constants

class EducationalBackground:
    def __init__(self):
        self.surface = pygame.Surface((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT))
        self.create_pattern()
    
    def create_pattern(self):
        """Create clean educational pattern"""
        # Fill with base color
        self.surface.fill(constants.COLORS["BACKGROUND"])
        
        # Create font
        font = pygame.font.SysFont("Consolas", 18)
        
        # Python code snippets (very faint)
        code_snippets = [
            ("print('Learn Python')", 200, 150),
            ("def learn():", 400, 300),
            ("for i in range(5):", 600, 450),
            ("if correct:", 800, 200),
            ("list = [1,2,3]", 300, 500),
            ("import pygame", 900, 400),
            ("class Snake:", 500, 100),
            ("while playing:", 700, 600),
            ("score += 1", 1000, 300),
            ("# EduSnake", 150, 650),
        ]
        
        for text, x, y in code_snippets:
            # Render with low opacity
            text_surface = font.render(text, True, (180, 200, 220))
            
            # Create transparent surface
            alpha_surface = pygame.Surface(text_surface.get_size(), pygame.SRCALPHA)
            alpha_surface.blit(text_surface, (0, 0))
            alpha_surface.set_alpha(25)  # ~10% opacity
            
            self.surface.blit(alpha_surface, (x, y))
        
        # Add Python brackets (very subtle)
        bracket_font = pygame.font.SysFont("Consolas", 28, bold=True)
        brackets = [
            ("{ }", 80, 80),
            ("[ ]", 1170, 80),
            ("( )", 80, 640),
            ("< >", 1170, 640),
        ]
        
        for text, x, y in brackets:
            bracket_surface = bracket_font.render(text, True, (100, 150, 220))
            alpha_surface = pygame.Surface(bracket_surface.get_size(), pygame.SRCALPHA)
            alpha_surface.blit(bracket_surface, (0, 0))
            alpha_surface.set_alpha(15)  # ~6% opacity
            self.surface.blit(alpha_surface, (x, y))
    
    def draw(self, surface):
        """Draw the background"""
        surface.blit(self.surface, (0, 0))