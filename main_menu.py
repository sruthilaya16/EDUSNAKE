"""
Main menu screen with GLOWING title at TOP CENTER
"""

import pygame
import constants
from game.ui.button import Button
from game.audio_manager import AudioManager

class MainMenu:
    def __init__(self, screen_manager):
        self.screen_manager = screen_manager
        self.buttons = []
        
        # For glowing effect
        self.glow_phase = 0
        self.glow_speed = 0.05
        
        # Calculate positions
        button_width = 300
        button_height = 60
        start_y = 300  # Buttons start position
        spacing = 20
        
        # Create buttons
        def _with_click(fn):
            def _inner():
                AudioManager.play("click")
                fn()
            return _inner

        button_data = [
            ("START GAME",   _with_click(lambda: screen_manager.switch_to(constants.STATES["MODE_SELECT"]))),
            ("LEADERBOARD",  _with_click(lambda: screen_manager.switch_to(constants.STATES["LEADERBOARD"]))),
            ("SETTINGS",     _with_click(lambda: screen_manager.switch_to(constants.STATES["SETTINGS"]))),
            ("HOW TO PLAY",  _with_click(lambda: screen_manager.switch_to(constants.STATES["HOW_TO_PLAY"]))),
            ("EXIT",         _with_click(lambda: pygame.event.post(pygame.event.Event(pygame.QUIT)))),
        ]

        for i, (text, action) in enumerate(button_data):
            x = constants.CENTER_X - button_width // 2
            y = start_y + i * (button_height + spacing)
            button = Button(x, y, button_width, button_height,
                           text, action)
            self.buttons.append(button)
        
        # Title font (larger for glow effect)
        self.title_font = pygame.font.SysFont("Arial", 84, bold=True)
        self.subtitle_font = pygame.font.SysFont("Arial", 28)
        
        # Title position (TOP CENTER - same as before)
        self.title_y = 150  # Same vertical position as before
    
    def handle_event(self, event):
        """Handle events for main menu"""
        for button in self.buttons:
            button.handle_event(event)
    
    def update(self):
        """Update main menu - for glow animation"""
        for button in self.buttons:
            button.update()
        
        # Update glow phase for pulsing effect
        self.glow_phase += self.glow_speed
        if self.glow_phase > 100:
            self.glow_phase = 0
    
    def draw(self, surface):
        """Draw main menu with glowing title at TOP"""
        # Calculate glow intensity (pulse between 0.7 and 1.0)
        glow_intensity = 0.7 + 0.3 * (abs(50 - self.glow_phase) / 50)
        
        # Draw title with GLOW effect (multiple layers)
        title_text = "EDUSNAKE"
        
        # Layer 1: Outer glow (blurred effect)
        glow_color = (
            int(79 * glow_intensity),   # R - Python blue
            int(195 * glow_intensity),  # G
            int(247 * glow_intensity)   # B
        )
        
        # Draw multiple offset copies for glow effect
        offsets = [(-2, -2), (-2, 2), (2, -2), (2, 2), 
                  (0, -3), (0, 3), (-3, 0), (3, 0)]
        
        for dx, dy in offsets:
            glow_title = self.title_font.render(title_text, True, 
                                               (glow_color[0]//3, 
                                                glow_color[1]//3, 
                                                glow_color[2]//3, 100))
            glow_rect = glow_title.get_rect(center=(constants.CENTER_X + dx, 
                                                   self.title_y + dy))
            surface.blit(glow_title, glow_rect)
        
        # Layer 2: Main title (brighter center)
        main_title = self.title_font.render(title_text, True, glow_color)
        main_rect = main_title.get_rect(center=(constants.CENTER_X, self.title_y))
        surface.blit(main_title, main_rect)
        
        # Layer 3: Inner highlight (white core)
        highlight_intensity = min(1.0, glow_intensity + 0.2)
        highlight_title = self.title_font.render(title_text, True, 
                                                (int(255 * highlight_intensity),
                                                 int(255 * highlight_intensity),
                                                 int(255 * highlight_intensity)))
        highlight_rect = highlight_title.get_rect(center=(constants.CENTER_X, self.title_y))
        # Blend highlight (50% opacity)
        highlight_surface = pygame.Surface(highlight_title.get_size(), pygame.SRCALPHA)
        highlight_surface.blit(highlight_title, (0, 0))
        highlight_surface.set_alpha(128)  # 50% opacity
        surface.blit(highlight_surface, highlight_rect)
        
        # Draw subtitle (below title)
        subtitle = self.subtitle_font.render(
            "Learn Python Through Play", 
            True, constants.COLORS["TEXT"])
        subtitle_rect = subtitle.get_rect(
            center=(constants.CENTER_X, self.title_y + 70))
        surface.blit(subtitle, subtitle_rect)
        
        # Draw buttons (below subtitle)
        for button in self.buttons:
            button.draw(surface)