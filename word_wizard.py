"""
WORD WIZARD MODE - WITH 4-LEVEL SYSTEM
Snake collects letters from checkpoints, then player unscrambles words
WITH START PAUSE FOR EACH NEW WORD
"""

import pygame
import constants
import random
from game.ui.button import Button
from game.snake import Snake
from game.screens.leaderboard import NameEntryOverlay, add_score, qualifies
from game.audio_manager import AudioManager

class WordWizard:
    def __init__(self, screen_manager):
        self.screen_manager = screen_manager
        self.screen = screen_manager.screen
        
        # Game states
        self.game_state = "COLLECTING"  # "COLLECTING", "PUZZLE", "REVEAL", "LEVEL_COMPLETE", "GAME_OVER"
        self.game_over = False
        self.last_time = pygame.time.get_ticks()

        # Name entry overlay
        self.name_entry = None
        self.score_saved = False

        # NEW: Track if movement has started for current word
        self.movement_started = False
        
        # Level system
        self.current_level = 1
        self.max_levels = 4
        self.words_solved_in_level = 0
        self.words_per_level = 5  # 5 words per level
        self.total_words_solved = 0
        self.total_score = 0
        self.wrong_attempts = 0
        self.max_wrong_attempts = 3
        
        print(f"Starting Word Wizard Mode - Level {self.current_level}")
        
        # Setup level-specific word database
        self.setup_word_databases()
        
        # Create snake FIRST (before setup_next_word)
        self.snake = Snake()
        self.snake.speed = 10.0
        
        # Initialize snake body with multiple segments
        start_x, start_y = 10, 8
        self.snake.body = [(start_x, start_y)]
        for i in range(1, 3):
            self.snake.body.append((start_x - i, start_y))
        
        self.snake.direction = (1, 0)
        self.snake.length = len(self.snake.body)
        self.snake.is_moving = False  # Start not moving
        
        # Setup first word puzzle (now snake exists)
        self.setup_next_word()
        
        # Create checkpoints for letters
        self.create_checkpoints()
        
        # Puzzle variables
        self.selected_letter = None
        self.answer_slots = []
        self.dragging = False
        
        # Level completion stats
        self.level_stats = {
            "accuracy": 0,
            "time_taken": 0,
            "level_score": 0,
            "wrong_attempts": 0
        }
        self.level_start_time = pygame.time.get_ticks()
        
        # UI
        self.create_buttons()
        
        # Load fonts
        self.load_fonts()
    
    def load_fonts(self):
        """Load fonts"""
        self.title_font = pygame.font.Font(None, 28)
        self.letter_font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 20)
        self.code_font = pygame.font.Font(None, 24)
        self.gameover_font = pygame.font.Font(None, 48)
        self.levelcomplete_font = pygame.font.Font(None, 36)
        
    def setup_word_databases(self):
        """Setup words organized by level"""
        self.level_databases = {
            1: [  # Level 1: Basic Keywords
                {"term": "IF", "jumbled": ["F", "I"], "category": "Condition",
                 "example": 'if x > 10:', "explanation": "Executes code if condition is true", "points": 60},
                {"term": "FOR", "jumbled": ["R", "O", "F"], "category": "Loop",
                 "example": 'for i in range(5):', "explanation": "Repeats code for each item", "points": 70},
                {"term": "DEF", "jumbled": ["E", "F", "D"], "category": "Function",
                 "example": 'def greet():', "explanation": "Defines a new function", "points": 70},
                {"term": "INT", "jumbled": ["N", "T", "I"], "category": "Data Type",
                 "example": 'age = 25', "explanation": "Whole number data type", "points": 70},
                {"term": "AND", "jumbled": ["N", "D", "A"], "category": "Operator",
                 "example": 'if x > 0 and x < 10:', "explanation": "Logical AND operator", "points": 60},
                {"term": "OR", "jumbled": ["R", "O"], "category": "Operator",
                 "example": 'if x == 5 or x == 10:', "explanation": "Logical OR operator", "points": 50},
                {"term": "NOT", "jumbled": ["T", "O", "N"], "category": "Operator",
                 "example": 'if not x:', "explanation": "Logical NOT operator", "points": 60},
            ],
            2: [  # Level 2: Data Types
                {"term": "LIST", "jumbled": ["S", "T", "I", "L"], "category": "Data Type",
                 "example": 'colors = ["red", "green", "blue"]', "explanation": "Ordered collection of items", "points": 80},
                {"term": "STR", "jumbled": ["T", "R", "S"], "category": "Data Type",
                 "example": 'name = "Python"', "explanation": "Text data type", "points": 70},
                {"term": "BOOL", "jumbled": ["O", "L", "B", "O"], "category": "Data Type",
                 "example": 'is_active = True', "explanation": "True or False value", "points": 80},
                {"term": "TUPLE", "jumbled": ["E", "P", "U", "L", "T"], "category": "Data Type",
                 "example": 'coordinates = (10, 20)', "explanation": "Immutable collection", "points": 90},
                {"term": "DICT", "jumbled": ["C", "T", "I", "D"], "category": "Data Type",
                 "example": 'person = {"name": "John"}', "explanation": "Key-value pairs", "points": 80},
                {"term": "SET", "jumbled": ["T", "E", "S"], "category": "Data Type",
                 "example": 'unique = {1, 2, 3}', "explanation": "Unordered unique elements", "points": 70},
                {"term": "FLOAT", "jumbled": ["A", "O", "F", "L", "T"], "category": "Data Type",
                 "example": 'price = 19.99', "explanation": "Decimal number data type", "points": 80},
            ],
            3: [  # Level 3: Functions
                {"term": "PRINT", "jumbled": ["R", "N", "T", "I", "P"], "category": "Function",
                 "example": 'print("Hello World")', "explanation": "Displays output to console", "points": 100},
                {"term": "INPUT", "jumbled": ["T", "P", "U", "N", "I"], "category": "Function",
                 "example": 'name = input("Enter name: ")', "explanation": "Gets user input", "points": 100},
                {"term": "RANGE", "jumbled": ["A", "G", "E", "N", "R"], "category": "Function",
                 "example": 'for i in range(10):', "explanation": "Generates sequence of numbers", "points": 100},
                {"term": "LEN", "jumbled": ["N", "E", "L"], "category": "Function",
                 "example": 'length = len(my_list)', "explanation": "Returns length of object", "points": 70},
                {"term": "TYPE", "jumbled": ["Y", "E", "P", "T"], "category": "Function",
                 "example": 'print(type(x))', "explanation": "Returns data type of object", "points": 80},
                {"term": "OPEN", "jumbled": ["E", "N", "P", "O"], "category": "Function",
                 "example": 'file = open("data.txt")', "explanation": "Opens a file", "points": 80},
                {"term": "EXIT", "jumbled": ["T", "I", "E", "X"], "category": "Function",
                 "example": 'exit()', "explanation": "Exits the program", "points": 80},
            ],
            4: [  # Level 4: Advanced Concepts
                {"term": "IMPORT", "jumbled": ["O", "R", "T", "M", "P", "I"], "category": "Module",
                 "example": 'import math', "explanation": "Imports a module", "points": 110},
                {"term": "RETURN", "jumbled": ["E", "U", "R", "T", "N", "R"], "category": "Function",
                 "example": 'def add(x, y):\n    return x + y', "explanation": "Returns value from function", "points": 110},
                {"term": "CLASS", "jumbled": ["S", "S", "L", "A", "C"], "category": "OOP",
                 "example": 'class Dog:\n    def bark(self):', "explanation": "Defines a class", "points": 100},
                {"term": "MODULE", "jumbled": ["U", "E", "L", "D", "M", "O"], "category": "Module",
                 "example": 'import my_module', "explanation": "Python file containing code", "points": 110},
                {"term": "WHILE", "jumbled": ["E", "H", "L", "I", "W"], "category": "Loop",
                 "example": 'while x < 10:', "explanation": "Repeats while condition is true", "points": 90},
                {"term": "ELSE", "jumbled": ["S", "E", "L", "E"], "category": "Condition",
                 "example": 'else:', "explanation": "Executes when 'if' is false", "points": 80},
                {"term": "TRY", "jumbled": ["T", "R", "Y"], "category": "Exception",
                 "example": 'try:\n    x = 1/0', "explanation": "Tries code that might cause error", "points": 70},
            ]
        }
        
        # Track used words per level
        self.used_words_by_level = {1: [], 2: [], 3: [], 4: []}
    
    def setup_next_word(self):
        """Setup a new word puzzle for current level"""
        level_db = self.level_databases[self.current_level]
        used_words = self.used_words_by_level[self.current_level]
        
        # If all words in level used, reset
        if len(used_words) >= len(level_db):
            used_words.clear()
        
        # Pick a random word NOT recently used in this level
        available_words = [i for i in range(len(level_db)) if i not in used_words]
        
        if available_words:
            word_index = random.choice(available_words)
        else:
            word_index = random.randint(0, len(level_db) - 1)
        
        used_words.append(word_index)
        # Keep only last 5 used words in memory
        if len(used_words) > 5:
            used_words.pop(0)
        
        self.current_word = level_db[word_index].copy()
        self.collected_letters = []
        self.revealed_letters = ["?"] * len(self.current_word["term"])
        
        # RESET MOVEMENT FLAG FOR NEW WORD - SNAKE WILL BE STATIC
        self.movement_started = False
        self.snake.direction = (0, 0)
        self.snake.is_moving = False
        
        print(f"Level {self.current_level} - New word: {self.current_word['term']}")
        print(f"Words solved in level: {self.words_solved_in_level}/{self.words_per_level}")
    
    def create_checkpoints(self):
        """Create letter checkpoints"""
        self.checkpoints = []
        cell_size = self.snake.cell_size
        grid_width = constants.SCREEN_WIDTH // cell_size
        grid_height = (constants.SCREEN_HEIGHT - 120) // cell_size
        
        min_y = 6
        max_y = 20
        
        for i, letter in enumerate(self.current_word["jumbled"]):
            attempts = 0
            while attempts < 50:
                x = random.randint(5, grid_width - 6)
                y = random.randint(min_y, max_y)
                
                if (x, y) not in self.snake.body:
                    too_close = False
                    for cp in self.checkpoints:
                        dx = abs(cp["position"][0] - x)
                        dy = abs(cp["position"][1] - y)
                        if dx < 5 and dy < 5:
                            too_close = True
                            break
                    
                    if not too_close:
                        self.checkpoints.append({
                            "letter": letter,
                            "position": (x, y),
                            "collected": False,
                            "color": self.get_checkpoint_color(i),
                            "index": i
                        })
                        break
                
                attempts += 1
            
            if attempts >= 50:
                x = 8 + i * 5
                y = min_y + 3
                self.checkpoints.append({
                    "letter": letter,
                    "position": (x, y),
                    "collected": False,
                    "color": self.get_checkpoint_color(i),
                    "index": i
                })
    
    def get_checkpoint_color(self, index):
        """Get color for checkpoint"""
        colors = [
            (255, 120, 120),
            (120, 255, 120),  
            (120, 120, 255),
            (255, 255, 120),
            (255, 120, 255),
            (120, 255, 255),
            (255, 180, 120),
        ]
        return colors[index % len(colors)]
    
    def create_buttons(self):
        """Create UI buttons"""
        # Small X button at top-right corner - FIXED ALIGNMENT
        self.quit_button = Button(
            constants.SCREEN_WIDTH - 35,  # Changed from -45 to -35
            8,                            # Changed from 10 to 8
            28, 28,                       # Slightly smaller
            "X",
            lambda: self.screen_manager.switch_to("mode_select"),
            font_size=18,                  # Smaller font
            color=(200, 60, 60),
            hover_color=(255, 100, 100)
        )
        
        self.check_button = Button(
            constants.CENTER_X - 100,
            500,
            200, 45,
            "✓ CHECK ANSWER",
            self.check_answer,
            font_size=26
        )
        
        self.shuffle_button = Button(
            constants.CENTER_X - 100,
            550,
            200, 45,
            "🔀 SHUFFLE",
            self.shuffle_letters,
            font_size=26
        )
        
        self.continue_button = Button(
            constants.CENTER_X - 100,
            500,
            200, 45,
            "➜ CONTINUE",
            self.next_word,
            font_size=26
        )
        
        # LEVEL COMPLETE BUTTONS
        self.next_level_button = Button(
            constants.CENTER_X - 100,
            400,
            200, 45,
            f"➜ CONTINUE TO LEVEL {min(self.current_level + 1, self.max_levels)}",
            self.go_to_next_level,
            font_size=24
        )
        
        self.replay_level_button = Button(
            constants.CENTER_X - 100,
            450,
            200, 45,
            "🔄 REPLAY LEVEL",
            self.replay_level,
            font_size=24
        )
        
        self.level_menu_button = Button(
            constants.CENTER_X - 100,
            500,
            200, 45,
            "📋 BACK TO MENU",
            lambda: self.screen_manager.switch_to("mode_select"),
            font_size=24
        )
        
        # GAME OVER BUTTONS
        self.restart_button = Button(
            constants.CENTER_X - 110,
            450,
            100, 40,
            "🔄 RESTART",
            self.restart_game,
            font_size=24
        )
        
        self.menu_button = Button(
            constants.CENTER_X + 10,
            450,
            100, 40,
            "📋 MENU",
            lambda: self.screen_manager.switch_to("mode_select"),
            font_size=24
        )
    
    def check_checkpoint_collision(self):
        """Check if snake collected a checkpoint"""
        head_pos = self.snake.get_head_position()
        
        for checkpoint in self.checkpoints:
            if not checkpoint["collected"] and head_pos == checkpoint["position"]:
                checkpoint["collected"] = True
                self.collected_letters.append(checkpoint["letter"])
                
                idx = checkpoint["index"]
                self.revealed_letters[idx] = checkpoint["letter"]
                
                self.snake.score += 20
                AudioManager.play("letter")
                print(f"Letter collected! +20 points: {checkpoint['letter']}")
                print(f"Revealed letters: {' '.join(self.revealed_letters)}")
                
                if len(self.collected_letters) == len(self.current_word["jumbled"]):
                    self.all_letters_collected()
                
                return True
        return False
    
    def all_letters_collected(self):
        """When all letters are collected, show puzzle"""
        self.game_state = "PUZZLE"
        self.setup_puzzle_interface()
        print(f"All letters collected! Time to unscramble")
        
    def setup_puzzle_interface(self):
        """Setup the word puzzle interface - FIXED WITH PROPER SCRAMBLING"""
        # Get the collected letters
        self.puzzle_letters = self.collected_letters.copy()
        
        # DEBUG: Show what we have
        print(f"Collected letters: {self.collected_letters}")
        print(f"Puzzle letters before shuffle: {self.puzzle_letters}")
        print(f"Correct word: {self.current_word['term']}")
        print(f"Jumbled from database: {self.current_word['jumbled']}")
        
        # Get the correct order
        correct_order = list(self.current_word["term"])
        
        # If letters are already in correct order from collection, shuffle them
        if self.puzzle_letters == correct_order:
            print("Letters are in correct order, shuffling...")
            random.shuffle(self.puzzle_letters)
        
        # Double-check they're not in correct order
        max_attempts = 5
        for attempt in range(max_attempts):
            if self.puzzle_letters == correct_order:
                random.shuffle(self.puzzle_letters)
            else:
                break
        
        print(f"Final scrambled letters: {self.puzzle_letters}")
        
        self.answer_slots = ["_"] * len(self.current_word["term"])
        
        letter_spacing = 70
        start_x = constants.CENTER_X - (len(self.puzzle_letters) * letter_spacing) // 2
        
        self.letter_positions = []
        for i, letter in enumerate(self.puzzle_letters):
            self.letter_positions.append({
                "letter": letter,
                "rect": pygame.Rect(start_x + i * letter_spacing, 450, 55, 55),
                "in_slot": False,
                "slot_index": -1
            })
        
        self.slot_positions = []
        start_x = constants.CENTER_X - (len(self.answer_slots) * 70) // 2
        
        for i in range(len(self.answer_slots)):
            self.slot_positions.append({
                "rect": pygame.Rect(start_x + i * 70, 350, 55, 55),
                "filled": False,
                "letter": None
            })
    
    def check_answer(self):
        """Check if the current arrangement is correct"""
        player_answer = ""
        for slot in self.slot_positions:
            if slot["filled"]:
                player_answer += slot["letter"]
            else:
                player_answer += "_"
        
        correct_answer = self.current_word["term"]
        
        print(f"Player answer: {player_answer}")
        print(f"Correct answer: {correct_answer}")
        
        if player_answer == correct_answer:
            self.game_state = "REVEAL"
            self.snake.score += self.current_word["points"]
            self.words_solved_in_level += 1
            self.total_words_solved += 1
            AudioManager.play("word_ok")
            
            print(f"✅ Correct! Words solved in level: {self.words_solved_in_level}/{self.words_per_level}")
            
            for _ in range(2):
                self.snake.grow()
            
            # Check if level is complete
            self.check_level_complete()
        else:
            self.wrong_attempts += 1
            AudioManager.play("word_bad")
            print(f"❌ Wrong attempt: {self.wrong_attempts}/3")
            
            if self.wrong_attempts >= self.max_wrong_attempts:
                self.game_state = "REVEAL"
                print("📚 Too many wrong attempts! Showing answer...")
    
    def check_level_complete(self):
        """Check if level is complete"""
        if self.words_solved_in_level >= self.words_per_level:
            # Calculate level stats
            current_time = pygame.time.get_ticks()
            time_taken = (current_time - self.level_start_time) // 1000
            
            self.level_stats = {
                "accuracy": min(100, int((self.words_solved_in_level / self.words_per_level) * 100)),
                "time_taken": time_taken,
                "level_score": self.snake.score,
                "wrong_attempts": self.wrong_attempts
            }
            self.game_state = "LEVEL_COMPLETE"
            print(f"🎉 LEVEL {self.current_level} COMPLETE!")
            return True
        return False
    
    def go_to_next_level(self):
        """Proceed to next level"""
        if self.current_level < self.max_levels:
            self.current_level += 1
            self.words_solved_in_level = 0
            self.used_words_by_level[self.current_level].clear()
            self.game_state = "COLLECTING"
            self.level_start_time = pygame.time.get_ticks()
            self.setup_next_word()
            self.create_checkpoints()
            self.reset_snake()
            print(f"Starting Level {self.current_level}")
        else:
            # All levels complete!
            print("🎊 ALL LEVELS COMPLETE!")
            self.screen_manager.switch_to("mode_select")
    
    def replay_level(self):
        """Replay current level"""
        self.words_solved_in_level = 0
        self.used_words_by_level[self.current_level].clear()
        self.snake.score = 0
        self.game_state = "COLLECTING"
        self.level_start_time = pygame.time.get_ticks()
        self.setup_next_word()
        self.create_checkpoints()
        self.reset_snake()
        print(f"Replaying Level {self.current_level}")
    
    def reset_snake(self):
        """Reset snake position"""
        start_x, start_y = 10, 8
        self.snake.body = [(start_x, start_y)]
        for i in range(1, 3):
            self.snake.body.append((start_x - i, start_y))
        self.snake.direction = (1, 0)
        self.snake.length = len(self.snake.body)
    
    def shuffle_letters(self):
        """Shuffle the puzzle letters"""
        # Collect all letters that are not in slots
        available_letters = []
        for letter_pos in self.letter_positions:
            if not letter_pos["in_slot"]:
                available_letters.append(letter_pos["letter"])
        
        # Also collect letters from slots
        for letter_pos in self.letter_positions:
            if letter_pos["in_slot"]:
                slot_idx = letter_pos["slot_index"]
                self.slot_positions[slot_idx]["filled"] = False
                self.slot_positions[slot_idx]["letter"] = None
                available_letters.append(letter_pos["letter"])
                letter_pos["in_slot"] = False
                letter_pos["slot_index"] = -1
        
        # Shuffle all letters
        random.shuffle(available_letters)
        
        # Redistribute letters
        letter_spacing = 70
        start_x = constants.CENTER_X - (len(available_letters) * letter_spacing) // 2
        
        for i, letter_pos in enumerate(self.letter_positions):
            letter_pos["letter"] = available_letters[i]
            letter_pos["rect"].x = start_x + i * letter_spacing
            letter_pos["rect"].y = 450
            letter_pos["in_slot"] = False
            letter_pos["slot_index"] = -1
        
        print("Letters shuffled!")
        print(f"New arrangement: {available_letters}")
    
    def next_word(self):
        """Move to next word"""
        self.game_state = "COLLECTING"
        self.wrong_attempts = 0
        
        self.setup_next_word()
        self.create_checkpoints()
        
        # Reset snake position (keep body segments)
        start_x, start_y = 10, 8
        self.snake.body = [(start_x, start_y)]
        for i in range(1, 3):
            self.snake.body.append((start_x - i, start_y))
        self.snake.direction = (1, 0)
        self.snake.length = len(self.snake.body)
    
    def restart_game(self):
        """Restart the game"""
        self.game_over = False
        self.game_state = "COLLECTING"
        self.last_time = pygame.time.get_ticks()
        self.level_start_time = pygame.time.get_ticks()
        self.name_entry = None
        self.score_saved = False
        self.current_level = 1
        self.words_solved_in_level = 0
        self.total_words_solved = 0
        self.total_score = 0
        self.wrong_attempts = 0
        self.movement_started = False
        
        # Reset used words
        self.used_words_by_level = {1: [], 2: [], 3: [], 4: []}
        
        self.setup_next_word()
        
        # Reset snake
        self.snake = Snake()
        self.snake.speed = 10.0
        start_x, start_y = 10, 8
        self.snake.body = [(start_x, start_y)]
        for i in range(1, 3):
            self.snake.body.append((start_x - i, start_y))
        self.snake.direction = (1, 0)
        self.snake.length = len(self.snake.body)
        self.snake.score = 0
        
        self.create_checkpoints()
    
    def handle_event(self, event):
        """Handle events"""
        self.quit_button.handle_event(event)

        # Name entry overlay intercepts all input
        if self.name_entry and not self.name_entry.done:
            self.name_entry.handle_event(event)
            return

        if self.game_over:
            self.restart_button.handle_event(event)
            self.menu_button.handle_event(event)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_r:
                    self.restart_game()
                elif event.key == pygame.K_ESCAPE or event.key == pygame.K_m:
                    self.screen_manager.switch_to("mode_select")
            return
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.screen_manager.switch_to("mode_select")
            
            # FOR EACH NEW WORD: Start movement on first arrow key press
            if not self.game_over and self.game_state == "COLLECTING":
                if not self.movement_started:
                    if event.key in [pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT,
                                    pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d]:
                        self.movement_started = True
                        # Set initial direction based on first key press
                        if event.key == pygame.K_UP or event.key == pygame.K_w:
                            self.snake.direction = (0, -1)
                        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                            self.snake.direction = (0, 1)
                        elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                            self.snake.direction = (-1, 0)
                        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                            self.snake.direction = (1, 0)
                        self.snake.is_moving = True
                else:
                    # Normal direction changes after movement started
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.snake.change_direction((0, -1))
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.snake.change_direction((0, 1))
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        self.snake.change_direction((-1, 0))
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        self.snake.change_direction((1, 0))
        
        if self.game_state == "PUZZLE":
            self.check_button.handle_event(event)
            self.shuffle_button.handle_event(event)
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    
                    for i, letter_pos in enumerate(self.letter_positions):
                        if letter_pos["rect"].collidepoint(mouse_pos) and not letter_pos["in_slot"]:
                            self.selected_letter = i
                            self.dragging = True
                            break
            
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and self.dragging and self.selected_letter is not None:
                    mouse_pos = pygame.mouse.get_pos()
                    
                    dropped_in_slot = False
                    for slot_idx, slot in enumerate(self.slot_positions):
                        if slot["rect"].collidepoint(mouse_pos) and not slot["filled"]:
                            letter_pos = self.letter_positions[self.selected_letter]
                            letter_pos["in_slot"] = True
                            letter_pos["slot_index"] = slot_idx
                            
                            slot["filled"] = True
                            slot["letter"] = letter_pos["letter"]
                            
                            dropped_in_slot = True
                            break
                    
                    if not dropped_in_slot:
                        self.letter_positions[self.selected_letter]["in_slot"] = False
                        self.letter_positions[self.selected_letter]["slot_index"] = -1
                        
                        if self.letter_positions[self.selected_letter]["slot_index"] != -1:
                            old_slot_idx = self.letter_positions[self.selected_letter]["slot_index"]
                            self.slot_positions[old_slot_idx]["filled"] = False
                            self.slot_positions[old_slot_idx]["letter"] = None
                    
                    self.dragging = False
                    self.selected_letter = None
            
            elif event.type == pygame.MOUSEMOTION and self.dragging:
                if self.selected_letter is not None:
                    self.letter_positions[self.selected_letter]["rect"].center = event.pos
        
        elif self.game_state == "REVEAL":
            self.continue_button.handle_event(event)
        
        elif self.game_state == "LEVEL_COMPLETE":
            self.next_level_button.handle_event(event)
            self.replay_level_button.handle_event(event)
            self.level_menu_button.handle_event(event)
    
    def update(self):
        """Update game"""
        self.quit_button.update()

        # Name entry overlay — freeze game while open
        if self.name_entry:
            self.name_entry.update()
            if self.name_entry.done and not self.score_saved:
                add_score("word_wizard", self.name_entry.player_name, self.snake.score)
                self.score_saved = True
            return

        if self.game_over:
            # Trigger name entry first frame of game over
            if not self.score_saved and self.name_entry is None:
                score = self.snake.score
                if qualifies("word_wizard", score):
                    from game.screens.leaderboard import load_leaderboard
                    entries = load_leaderboard().get("word_wizard", [])
                    rank = sum(1 for e in entries if e["score"] >= score) + 1
                    self.name_entry = NameEntryOverlay(score, max(1, rank))
                else:
                    self.score_saved = True
            self.restart_button.update()
            self.menu_button.update()
            return
        
        current_time = pygame.time.get_ticks()
        delta_time = (current_time - self.last_time) / 1000.0
        self.last_time = current_time
        
        if self.game_state == "COLLECTING":
            # Only update snake if movement has started
            if self.movement_started:
                self.snake.update(delta_time)
                self.check_checkpoint_collision()
            
            grid_width = constants.SCREEN_WIDTH // self.snake.cell_size
            grid_height = (constants.SCREEN_HEIGHT - 120) // self.snake.cell_size
            
            if self.snake.check_wall_collision(grid_width, grid_height):
                self.game_over = True
                AudioManager.play("die")
                print("💀 GAME OVER - Snake hit the wall!")
        
        elif self.game_state == "PUZZLE":
            self.check_button.update()
            self.shuffle_button.update()
        
        elif self.game_state == "REVEAL":
            self.continue_button.update()
        
        elif self.game_state == "LEVEL_COMPLETE":
            self.next_level_button.update()
            self.replay_level_button.update()
            self.level_menu_button.update()
    
    def draw(self, surface):
        """Draw game"""
        surface.fill(constants.COLORS["BACKGROUND"])

        if self.game_over:
            if self.name_entry is None or self.name_entry.done:
                self.draw_game_over(surface)
            if self.name_entry and not self.name_entry.done:
                self.name_entry.draw(surface)
            return
        
        # Draw grid
        for x in range(0, constants.SCREEN_WIDTH, self.snake.cell_size * 2):
            pygame.draw.line(surface, (50, 50, 70), 
                           (x, 120), (x, constants.SCREEN_HEIGHT), 1)
        for y in range(120, constants.SCREEN_HEIGHT, self.snake.cell_size * 2):
            pygame.draw.line(surface, (50, 50, 70),
                           (0, y), (constants.SCREEN_WIDTH, y), 1)
        
        # Draw X button (always on top)
        self.quit_button.draw(surface)
        
        if self.game_state == "COLLECTING":
            self.draw_collecting_state(surface)
        elif self.game_state == "PUZZLE":
            self.draw_puzzle_state(surface)
        elif self.game_state == "REVEAL":
            self.draw_reveal_state(surface)
        elif self.game_state == "LEVEL_COMPLETE":
            self.draw_level_complete(surface)
    
    def draw_collecting_state(self, surface):
        """Draw the letter collection phase - FIXED DRAWING ORDER"""
        # Show "Press arrow keys to start" message when snake is static
        if not self.movement_started and not self.game_over:
            start_font = pygame.font.Font(None, 24)
            start_text = start_font.render("Press arrow keys to start moving", True, (200, 200, 255))
            text_rect = start_text.get_rect(center=(constants.CENTER_X, constants.SCREEN_HEIGHT - 40))
            surface.blit(start_text, text_rect)
        
        # Draw checkpoints (these should be on top of snake)
        for checkpoint in self.checkpoints:
            x, y = checkpoint["position"]
            pixel_x = x * self.snake.cell_size
            pixel_y = y * self.snake.cell_size
            rect = pygame.Rect(pixel_x, pixel_y, 
                             self.snake.cell_size, self.snake.cell_size)
            
            if checkpoint["collected"]:
                pygame.draw.rect(surface, checkpoint["color"], rect, border_radius=10)
                pygame.draw.rect(surface, (255, 255, 255), rect, 3, border_radius=10)
                
                text = self.letter_font.render(checkpoint["letter"], True, (0, 0, 0))
                text_rect = text.get_rect(center=rect.center)
                surface.blit(text, text_rect)
            else:
                pygame.draw.rect(surface, checkpoint["color"], rect, 3, border_radius=10)
                pygame.draw.rect(surface, (255, 255, 255), rect, 1, border_radius=10)
                
                text = self.letter_font.render("?", True, checkpoint["color"])
                text_rect = text.get_rect(center=rect.center)
                surface.blit(text, text_rect)
        
        # Draw snake (behind checkpoints)
        self.snake.draw(surface)
        
        # Draw UI (on top of everything)
        self.draw_collecting_ui(surface)
    
    def draw_collecting_ui(self, surface):
        """Draw UI for collecting phase"""
        # Main panel
        panel = pygame.Rect(20, 20, constants.SCREEN_WIDTH - 40, 80)
        pygame.draw.rect(surface, (25, 25, 45, 220), panel, border_radius=8)
        pygame.draw.rect(surface, (100, 100, 160), panel, 2, border_radius=8)
        
        # Left section
        title = self.title_font.render("WORD WIZARD", True, (180, 180, 255))
        surface.blit(title, (35, 30))
        
        progress = self.small_font.render(
            f"Collect letters: {len(self.collected_letters)}/{len(self.current_word['jumbled'])}", 
            True, (150, 255, 150))
        surface.blit(progress, (35, 58))
        
        # Center: Show collected letters
        word_display = self.letter_font.render(
            " ".join(self.revealed_letters), 
            True, (255, 255, 200))
        word_rect = word_display.get_rect(center=(constants.CENTER_X, 60))
        surface.blit(word_display, word_rect)
        
        # Right section: Stats - moved left to make room for X button
        stats_panel = pygame.Rect(constants.SCREEN_WIDTH - 190, 25, 150, 70)
        pygame.draw.rect(surface, (35, 35, 55), stats_panel, border_radius=6)
        pygame.draw.rect(surface, (80, 80, 140), stats_panel, 1, border_radius=6)
        
        # Stats - adjusted positions
        level_label = self.small_font.render("Level:", True, (100, 200, 255))
        surface.blit(level_label, (constants.SCREEN_WIDTH - 180, 35))
        level_value = self.small_font.render(str(self.current_level), True, (255, 255, 255))
        surface.blit(level_value, (constants.SCREEN_WIDTH - 90, 35))
        
        words_label = self.small_font.render("Words:", True, (100, 255, 100))
        surface.blit(words_label, (constants.SCREEN_WIDTH - 180, 55))
        words_value = self.small_font.render(f"{self.words_solved_in_level}/{self.words_per_level}", True, (255, 255, 255))
        surface.blit(words_value, (constants.SCREEN_WIDTH - 90, 55))
        
        score_label = self.small_font.render("Score:", True, (255, 215, 0))
        surface.blit(score_label, (constants.SCREEN_WIDTH - 180, 75))
        score_value = self.small_font.render(str(self.snake.score), True, (255, 255, 255))
        surface.blit(score_value, (constants.SCREEN_WIDTH - 90, 75))
        
        # Level progress
        level_progress = self.small_font.render(
            f"Level {self.current_level}: {self.words_solved_in_level}/{self.words_per_level} words", 
            True, (200, 220, 255))
        level_rect = level_progress.get_rect(center=(constants.CENTER_X, 110))
        surface.blit(level_progress, level_rect)
    
    def draw_puzzle_state(self, surface):
        """Draw the word puzzle phase - FIXED TO MATCH IMAGE"""
        # FILL BACKGROUND (no overlay)
        surface.fill(constants.COLORS["BACKGROUND"])
        
        # Draw decorative grid
        for x in range(0, constants.SCREEN_WIDTH, 40):
            pygame.draw.line(surface, (40, 40, 60), (x, 0), (x, constants.SCREEN_HEIGHT), 1)
        for y in range(0, constants.SCREEN_HEIGHT, 40):
            pygame.draw.line(surface, (40, 40, 60), (0, y), (constants.SCREEN_WIDTH, y), 1)
        
        # Draw quit button
        self.quit_button.draw(surface)
        
        # Title
        title = self.title_font.render("WORD WIZARD", True, (180, 180, 255))
        surface.blit(title, (constants.CENTER_X - title.get_width()//2, 35))
        
        # Stats
        stats = self.small_font.render(
            f"Level {self.current_level} | Words: {self.words_solved_in_level}/{self.words_per_level} | Score: {self.snake.score}", 
            True, (200, 200, 255))
        surface.blit(stats, (constants.CENTER_X - stats.get_width()//2, 70))
        
        # Main instruction
        instruction = self.title_font.render("Drag letters to the slots above", True, (200, 200, 255))
        surface.blit(instruction, (constants.CENTER_X - instruction.get_width()//2, 150))
        
        # Category hint
        category = self.small_font.render(
            f"Unscramble this Python {self.current_word['category'].lower()}:", 
            True, (150, 220, 255))
        surface.blit(category, (constants.CENTER_X - category.get_width()//2, 200))
        
        # Draw answer slots (EMPTY boxes at the top)
        for i, slot in enumerate(self.slot_positions):
            # Empty slot box
            pygame.draw.rect(surface, (50, 50, 80), slot["rect"], border_radius=8)
            pygame.draw.rect(surface, (100, 100, 180), slot["rect"], 3, border_radius=8)
            
            # Draw letter if filled, otherwise underscore
            if slot["filled"]:
                letter_text = self.letter_font.render(slot["letter"], True, (255, 255, 200))
                letter_rect = letter_text.get_rect(center=slot["rect"].center)
                surface.blit(letter_text, letter_rect)
            else:
                underscore = self.letter_font.render("_", True, (150, 150, 150))
                underscore_rect = underscore.get_rect(center=slot["rect"].center)
                surface.blit(underscore, underscore_rect)
        
        # Draw available letters at the bottom (SCRAMBLED!)
        for letter_pos in self.letter_positions:
            if not letter_pos["in_slot"]:
                # Letter box
                pygame.draw.rect(surface, (70, 70, 120), letter_pos["rect"], border_radius=8)
                pygame.draw.rect(surface, (150, 150, 200), letter_pos["rect"], 3, border_radius=8)
                
                # Letter text
                letter_text = self.letter_font.render(letter_pos["letter"], True, (255, 255, 200))
                letter_rect = letter_text.get_rect(center=letter_pos["rect"].center)
                surface.blit(letter_text, letter_rect)
        
        # Draw buttons
        self.check_button.draw(surface)
        self.shuffle_button.draw(surface)
        
        # Wrong attempts counter
        if self.wrong_attempts > 0:
            wrong_text = self.small_font.render(
                f"Wrong attempts: {self.wrong_attempts}/3", 
                True, (255, 100, 100))
            surface.blit(wrong_text, (constants.CENTER_X - wrong_text.get_width()//2, 600))
        
        # Controls hint
        controls = self.small_font.render("Press SPACE to check answer | ESC for menu", True, (150, 150, 200))
        surface.blit(controls, (constants.CENTER_X - controls.get_width()//2, 650))
    
    def draw_reveal_state(self, surface):
        """Draw the educational reveal phase"""
        overlay = pygame.Surface((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        panel = pygame.Rect(100, 100, constants.SCREEN_WIDTH - 200, 400)
        pygame.draw.rect(surface, (30, 50, 30), panel, border_radius=15)
        pygame.draw.rect(surface, (100, 200, 100), panel, 4, border_radius=15)
        
        if self.wrong_attempts < self.max_wrong_attempts:
            message = "✅ CORRECT!"
            color = (100, 255, 100)
        else:
            message = "📚 HERE'S THE ANSWER"
            color = (255, 200, 100)
        
        title = self.title_font.render(message, True, color)
        surface.blit(title, (constants.CENTER_X - title.get_width()//2, 130))
        
        word_text = self.letter_font.render(
            f"The Python term is: {self.current_word['term']}", 
            True, (255, 255, 200))
        surface.blit(word_text, (constants.CENTER_X - word_text.get_width()//2, 180))
        
        example_title = self.small_font.render("Python Example:", True, (150, 200, 255))
        surface.blit(example_title, (constants.CENTER_X - example_title.get_width()//2, 220))
        
        example_text = self.code_font.render(
            self.current_word["example"], 
            True, (200, 220, 255))
        surface.blit(example_text, (constants.CENTER_X - example_text.get_width()//2, 250))
        
        explanation_title = self.small_font.render("Explanation:", True, (150, 200, 255))
        surface.blit(explanation_title, (constants.CENTER_X - explanation_title.get_width()//2, 300))
        
        explanation = self.current_word["explanation"]
        words = explanation.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + " " + word if current_line else word
            if self.code_font.size(test_line)[0] < panel.width - 40:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        for i, line in enumerate(lines):
            line_text = self.code_font.render(line, True, (220, 220, 200))
            surface.blit(line_text, (constants.CENTER_X - line_text.get_width()//2, 330 + i * 30))
        
        self.continue_button.draw(surface)
        
        stats_text = self.small_font.render(
            f"Level {self.current_level}: {self.words_solved_in_level}/{self.words_per_level} words | Score: {self.snake.score}", 
            True, (200, 200, 255))
        surface.blit(stats_text, (constants.CENTER_X - stats_text.get_width()//2, 470))
    
    def draw_level_complete(self, surface):
        """Draw level complete screen"""
        # Dark overlay
        overlay = pygame.Surface((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        # Main panel
        panel = pygame.Rect(100, 100, constants.SCREEN_WIDTH - 200, 450)
        pygame.draw.rect(surface, (30, 30, 70), panel, border_radius=15)
        pygame.draw.rect(surface, (100, 100, 200), panel, 4, border_radius=15)
        
        # Title
        title = self.levelcomplete_font.render(f"LEVEL {self.current_level} COMPLETE! ✅", True, (100, 255, 100))
        surface.blit(title, (constants.CENTER_X - title.get_width()//2, 130))
        
        # Level name
        level_names = {
            1: "Basic Keywords",
            2: "Data Types",
            3: "Functions", 
            4: "Advanced Concepts"
        }
        level_name = self.title_font.render(level_names[self.current_level], True, (180, 180, 255))
        surface.blit(level_name, (constants.CENTER_X - level_name.get_width()//2, 170))
        
        # Stats panel
        stats_panel = pygame.Rect(constants.CENTER_X - 150, 200, 300, 150)
        pygame.draw.rect(surface, (40, 40, 80), stats_panel, border_radius=10)
        pygame.draw.rect(surface, (80, 80, 160), stats_panel, 2, border_radius=10)
        
        # Stats
        words_text = self.small_font.render(f"Words Solved: {self.words_solved_in_level}/{self.words_per_level}", True, (200, 255, 200))
        surface.blit(words_text, (constants.CENTER_X - words_text.get_width()//2, 220))
        
        accuracy_text = self.small_font.render(f"Accuracy: {self.level_stats['accuracy']}%", True, (200, 255, 200))
        surface.blit(accuracy_text, (constants.CENTER_X - accuracy_text.get_width()//2, 250))
        
        score_text = self.small_font.render(f"Score: {self.level_stats['level_score']}", True, (255, 255, 150))
        surface.blit(score_text, (constants.CENTER_X - score_text.get_width()//2, 280))
        
        time_text = self.small_font.render(f"Time: {self.level_stats['time_taken']}s", True, (200, 200, 255))
        surface.blit(time_text, (constants.CENTER_X - time_text.get_width()//2, 310))
        
        # Update next level button text
        if self.current_level < self.max_levels:
            next_level_num = self.current_level + 1
            self.next_level_button.text = f"➜ CONTINUE TO LEVEL {next_level_num}"
            self.next_level_button.rect = pygame.Rect(constants.CENTER_X - 100, 400, 200, 45)
        else:
            self.next_level_button.text = "🏆 ALL LEVELS COMPLETE!"
            self.next_level_button.rect = pygame.Rect(constants.CENTER_X - 150, 400, 300, 45)
        
        # Buttons
        self.next_level_button.draw(surface)
        self.replay_level_button.draw(surface)
        self.level_menu_button.draw(surface)
        
        # Progress indicator
        progress = self.small_font.render(f"Progress: {self.current_level}/{self.max_levels} levels", True, (200, 200, 255))
        surface.blit(progress, (constants.CENTER_X - progress.get_width()//2, 380))
    
    def draw_game_over(self, surface):
        """Draw game over screen"""
        # Dark overlay
        overlay = pygame.Surface((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        # Game over panel
        panel = pygame.Rect(100, 150, constants.SCREEN_WIDTH - 200, 350)
        pygame.draw.rect(surface, (40, 30, 30), panel, border_radius=15)
        pygame.draw.rect(surface, (180, 80, 80), panel, 4, border_radius=15)
        
        # Game over text
        game_over_text = self.gameover_font.render("GAME OVER", True, (255, 100, 100))
        surface.blit(game_over_text, (constants.CENTER_X - game_over_text.get_width()//2, 180))
        
        # Message
        message = self.title_font.render("The snake hit the wall!", True, (255, 200, 200))
        surface.blit(message, (constants.CENTER_X - message.get_width()//2, 240))
        
        # Stats
        stats_panel = pygame.Rect(constants.CENTER_X - 150, 280, 300, 120)
        pygame.draw.rect(surface, (50, 40, 40), stats_panel, border_radius=10)
        pygame.draw.rect(surface, (100, 80, 80), stats_panel, 2, border_radius=10)
        
        # Final stats
        level_text = self.small_font.render(f"Level Reached: {self.current_level}", True, (200, 200, 255))
        surface.blit(level_text, (constants.CENTER_X - level_text.get_width()//2, 300))
        
        words_text = self.small_font.render(f"Words Solved: {self.total_words_solved}", True, (200, 255, 200))
        surface.blit(words_text, (constants.CENTER_X - words_text.get_width()//2, 330))
        
        score_text = self.small_font.render(f"Final Score: {self.snake.score}", True, (255, 255, 150))
        surface.blit(score_text, (constants.CENTER_X - score_text.get_width()//2, 360))
        
        # Buttons
        self.restart_button.draw(surface)
        self.menu_button.draw(surface)
        
        # Instructions
        instructions = self.small_font.render("Press SPACE to restart or ESC for menu", True, (200, 200, 255))
        surface.blit(instructions, (constants.CENTER_X - instructions.get_width()//2, 520))