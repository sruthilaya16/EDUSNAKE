"""
Manages screen transitions and state
UPDATED: Added Syntax Painter mode support
"""

import pygame
import constants
from game.background import EducationalBackground

class ScreenManager:
    def __init__(self, screen):
        self.screen = screen
        self.current_state = constants.STATES["MAIN_MENU"]
        self.previous_state = None
        
        # Create educational background
        self.background = EducationalBackground()
        
        # Store all screens
        self.screens = {
            constants.STATES["MAIN_MENU"]: None,
            constants.STATES["MODE_SELECT"]: None,
            constants.STATES["SETTINGS"]: None,
            constants.STATES["HOW_TO_PLAY"]: None,
            constants.STATES["LEADERBOARD"]: None,
            constants.STATES["GAME"]: None,
            "bug_hunter": None,        # Bug Hunter mode
            "word_wizard": None,       # Word Wizard mode
            "syntax_painter": None,    # NEW: Syntax Painter mode
        }
        
        # Load main menu first
        from game.screens.main_menu import MainMenu
        self.screens[constants.STATES["MAIN_MENU"]] = MainMenu(self)
    
    def switch_to(self, new_state):
        """Switch to a new screen"""
        # Store previous state
        self.previous_state = self.current_state
        self.current_state = new_state

        # FORCE CREATE NEW SCREEN EVERY TIME FOR GAME MODES
        if new_state == constants.STATES["GAME"]:
            from game.screens.game_screen import GameScreen
            self.screens[new_state] = GameScreen(self)  # Classic mode

        elif new_state == "bug_hunter":
            from game.screens.game_screen import GameScreen
            self.screens[new_state] = GameScreen(self, game_mode="bug_hunter")

        elif new_state == "word_wizard":
            from game.screens.word_wizard import WordWizard
            self.screens[new_state] = WordWizard(self)

        elif new_state == "syntax_painter":
            from game.syntax_painter import SyntaxPainterScreen
            self.screens[new_state] = SyntaxPainterScreen(self)

        elif new_state == constants.STATES["LEADERBOARD"]:
            # Always recreate so latest scores are shown
            from game.screens.leaderboard import Leaderboard
            self.screens[new_state] = Leaderboard(self)

        elif new_state == constants.STATES["HOW_TO_PLAY"]:
            # Always recreate so diagrams are fresh
            from game.screens.how_to_play import HowToPlay
            self.screens[new_state] = HowToPlay(self)

        # Load other screens if not loaded
        elif self.screens[new_state] is None:
            self.load_screen(new_state)
    
    def load_screen(self, screen_name):
        """Load a screen when needed"""
        if screen_name == constants.STATES["MODE_SELECT"]:
            from game.screens.mode_select import ModeSelect
            self.screens[screen_name] = ModeSelect(self)
            
        elif screen_name == constants.STATES["SETTINGS"]:
            from game.screens.settings import Settings
            self.screens[screen_name] = Settings(self)
            
        elif screen_name == constants.STATES["HOW_TO_PLAY"]:
            from game.screens.how_to_play import HowToPlay
            self.screens[screen_name] = HowToPlay(self)
            
        elif screen_name == constants.STATES["LEADERBOARD"]:
            from game.screens.leaderboard import Leaderboard
            self.screens[screen_name] = Leaderboard(self)  # always fresh
    
    def go_back(self):
        """Go back to previous screen"""
        if self.previous_state:
            # DESTROY game screen when leaving it
            if self.current_state in [constants.STATES["GAME"], "bug_hunter", 
                                      "word_wizard", "syntax_painter"]:
                self.screens[self.current_state] = None  # Destroy current game screen
            
            self.current_state, self.previous_state = self.previous_state, self.current_state
    
    def handle_event(self, event):
        """Handle events"""
        # ESC key handling
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.current_state == constants.STATES["MAIN_MENU"]:
                    pygame.event.post(pygame.event.Event(pygame.QUIT))
                else:
                    self.go_back()
        
        # Pass event to current screen
        current_screen = self.screens.get(self.current_state)
        if current_screen:
            current_screen.handle_event(event)
    
    def update(self):
        """Update current screen"""
        current_screen = self.screens.get(self.current_state)
        if current_screen:
            current_screen.update()
    
    def draw(self, surface):
        """Draw current screen with educational background"""
        # Draw educational background
        self.background.draw(surface)
        
        # Draw current screen
        current_screen = self.screens.get(self.current_state)
        if current_screen:
            current_screen.draw(surface)