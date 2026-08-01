"""
Mode selection screen - UPDATED WITH SYNTAX PAINTER
"""

import pygame
import constants
from game.ui.button import Button

class ModeSelect:
    def __init__(self, screen_manager):
        self.screen_manager = screen_manager
        self.buttons = []
        
        # Title font
        self.title_font = pygame.font.SysFont("Arial", 48, bold=True)
        self.desc_font = pygame.font.SysFont("Arial", 20)
        
        # Create mode buttons
        button_width = 350
        button_height = 80
        start_y = 200
        spacing = 30
        
        # ALL THREE MODES NOW WORKING (no Classic Snake)
        modes = [
            ("🐛 BUG HUNTER", "Fix Python code errors - Learn debugging"),
            ("🧩 JUMBLED WORDS", "Collect letters to form Python terms"),
            ("🎨 SYNTAX PAINTER", "Paint code with correct syntax colors"),  # UPDATED: Now works!
        ]
        
        for i, (title, desc) in enumerate(modes):
            x = constants.CENTER_X - button_width // 2
            y = start_y + i * (button_height + spacing)
            
            # Create button WITH action
            if i == 0:  # Bug Hunter
                action = lambda: self.screen_manager.switch_to("bug_hunter")
            elif i == 1:  # Word Wizard
                action = lambda: self.screen_manager.switch_to("word_wizard")
            else:  # Syntax Painter (i == 2)
                action = lambda: self.screen_manager.switch_to("syntax_painter")
            
            button = Button(x, y, button_width, button_height, 
                           title, action, font_size=28)
            self.buttons.append((button, desc))
        
        # Add Back button
        self.back_button = Button(
            constants.CENTER_X - 100,
            650,
            200, 60,
            "← BACK",
            lambda: self.screen_manager.switch_to(constants.STATES["MAIN_MENU"]),
            font_size=28
        )
    
    def handle_event(self, event):
        """Handle events"""
        for button, _ in self.buttons:
            button.handle_event(event)
        self.back_button.handle_event(event)
    
    def update(self):
        """Update screen"""
        for button, _ in self.buttons:
            button.update()
        self.back_button.update()
    
    def draw(self, surface):
        """Draw screen"""
        # Title
        title = self.title_font.render("SELECT MODE", True, 
                                      constants.COLORS["PRIMARY"])
        title_rect = title.get_rect(center=(constants.CENTER_X, 120))
        surface.blit(title, title_rect)
        
        # Instruction
        instruction = self.desc_font.render(
            "Choose your learning adventure:", 
            True, constants.COLORS["TEXT"])
        instruction_rect = instruction.get_rect(
            center=(constants.CENTER_X, 170))
        surface.blit(instruction, instruction_rect)
        
        # Draw buttons with descriptions
        for button, desc in self.buttons:
            button.draw(surface)
            
            # Draw description below button
            desc_text = self.desc_font.render(desc, True, 
                                            constants.COLORS["TEXT"])
            desc_rect = desc_text.get_rect(
                center=(constants.CENTER_X, button.rect.bottom + 15))
            surface.blit(desc_text, desc_rect)
        
        # Draw Back button
        self.back_button.draw(surface)