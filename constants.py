"""
Constants for EduSnake
"""

# Colors (RGB)
COLORS = {
    "BACKGROUND": (30, 30, 46),     # #1e1e2e
    "PRIMARY": (79, 195, 247),      # #4fc3f7 (Python blue)
    "SECONDARY": (255, 213, 79),    # #ffd54f (Python yellow)
    "ACCENT": (129, 199, 132),      # #81c784 (Success green)
    "TEXT": (224, 224, 224),        # #e0e0e0
    "BUTTON": (57, 73, 171),        # #3949ab
    "BUTTON_HOVER": (92, 107, 192), # #5c6bc0
    "BUTTON_TEXT": (255, 255, 255), # White
    "PANEL": (40, 40, 60),          # #28283c
    "BORDER": (100, 100, 140),      # #64648c
    
    # ===== SYNTAX PAINTING COLORS =====
    "SYNTAX_KEYWORD": (65, 105, 225),      # Royal Blue
    "SYNTAX_STRING": (255, 215, 0),        # Gold/Yellow
    "SYNTAX_NUMBER": (255, 140, 0),        # Dark Orange
    "SYNTAX_VARIABLE": (34, 139, 34),      # Forest Green
    "SYNTAX_FUNCTION": (138, 43, 226),     # Blue Violet
    "SYNTAX_OPERATOR": (220, 20, 60),      # Crimson Red
    "SYNTAX_UNPAINTED": (100, 100, 100),   # Gray (unpainted)
    "SYNTAX_CANVAS": (40, 40, 60),         # Canvas background
    "SYNTAX_CORRECT": (129, 199, 132),     # Light Green (correct paint)
    "SYNTAX_WRONG": (229, 115, 115),       # Light Red (wrong paint)
    "SYNTAX_HIGHLIGHT": (255, 255, 200),   # Highlight color for selection
}

# Screen dimensions
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
CENTER_X = SCREEN_WIDTH // 2
CENTER_Y = SCREEN_HEIGHT // 2

# Game states
STATES = {
    "MAIN_MENU": "main_menu",
    "MODE_SELECT": "mode_select",
    "SETTINGS": "settings",
    "HOW_TO_PLAY": "how_to_play",
    "LEADERBOARD": "leaderboard",
    "GAME": "game",                 # Classic Snake game screen
    "BUG_HUNTER": "bug_hunter",     # Bug Hunter mode
    "WORD_WIZARD": "word_wizard",   # Jumbled Words mode
    "SYNTAX_PAINTER": "syntax_painter",  # Syntax Painting mode
    "CLASSIC_SNAKE": "classic_snake",    # Traditional snake game
}

# ===== GAME CONSTANTS =====
CELL_SIZE = 20
SNAKE_SPEED = 10.0
INITIAL_SNAKE_LENGTH = 3
FOOD_SCORE = 10
BONUS_FOOD_SCORE = 50

# ===== FONT SIZES =====
FONT_SIZES = {
    "TITLE": 72,
    "HEADING": 48,
    "SUBHEADING": 32,
    "BODY": 24,
    "SMALL": 18,
    "TINY": 14,
}

# ===== SYNTAX PAINTER SETTINGS =====
PAINTING_AREA_WIDTH = 1000
PAINTING_AREA_HEIGHT = 300
TOKEN_PADDING = 10
TOKEN_HEIGHT = 45
PALETTE_HEIGHT = 70
PALETTE_BUTTON_SIZE = 50
PAINTING_TIME_LIMIT = 60  # seconds per level

# ===== WORD WIZARD SETTINGS =====
WORD_GRID_SIZE = 8
WORD_CELL_SIZE = 60
WORD_SCORE_PER_LETTER = 10
WORD_BONUS_COMPLETE = 100

# ===== BUG HUNTER SETTINGS =====
BUG_HUNTER_SPEED = 12.0
BUG_POINTS = 100
WRONG_TOKEN_PENALTY = 10
MAX_WRONG_TOKENS = 3

# ===== BUTTON DIMENSIONS =====
BUTTON_WIDTH = 200
BUTTON_HEIGHT = 50
BUTTON_MARGIN = 20
LARGE_BUTTON_WIDTH = 350
LARGE_BUTTON_HEIGHT = 80

# ===== TIMING =====
FPS = 60
TRANSITION_DURATION = 500  # milliseconds
ANIMATION_SPEED = 0.5

# ===== SOUND VOLUME =====
DEFAULT_VOLUME = 0.5
MUSIC_VOLUME = 0.3
EFFECTS_VOLUME = 0.7

# ===== FILE PATHS =====
HIGH_SCORE_FILE = "high_scores.json"
SETTINGS_FILE = "game_settings.json"
LEADERBOARD_FILE = "leaderboard.json"
WORD_LIST_FILE = "word_lists.json"

# ===== SCORING =====
SCORE_MULTIPLIER = 1.0
PERFECT_BONUS = 50
TIME_BONUS_MULTIPLIER = 2.0

# ===== DIFFICULTY LEVELS =====
DIFFICULTY = {
    "EASY": {"speed": 8.0, "time_multiplier": 1.5},
    "NORMAL": {"speed": 10.0, "time_multiplier": 1.0},
    "HARD": {"speed": 12.0, "time_multiplier": 0.75},
}

# ===== DIRECTION VECTORS =====
DIRECTIONS = {
    "UP": (0, -1),
    "DOWN": (0, 1),
    "LEFT": (-1, 0),
    "RIGHT": (1, 0),
    "NONE": (0, 0),
}

# ===== SNAKE COLORS =====
SNAKE_COLORS = {
    "HEAD": (79, 195, 247),    # Python blue
    "BODY": (129, 199, 132),   # Success green
    "TAIL": (255, 213, 79),    # Python yellow
}

# ===== FOOD COLORS =====
FOOD_COLORS = {
    "NORMAL": (255, 100, 100),   # Red
    "BONUS": (255, 215, 0),      # Gold
    "SPECIAL": (138, 43, 226),   # Purple
}