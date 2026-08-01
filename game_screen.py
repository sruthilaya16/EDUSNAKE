"""
Classic Snake Game - WITH BUG HUNTER MODE
Now supports both Classic Snake and Bug Hunter gameplay
SMALLER TEXT VERSION
WITH START PAUSE FOR BUG HUNTER (NO MESSAGE)
"""

import pygame
import constants
import os
import random
from game.ui.button import Button
from game.snake import Snake
from game.food import Food
from game.screens.leaderboard import NameEntryOverlay, add_score, qualifies
from game.audio_manager import AudioManager

class GameScreen:
    def __init__(self, screen_manager, game_mode="classic"):
        self.screen_manager = screen_manager
        self.game_mode = game_mode  # "classic" or "bug_hunter"
        
        # Game state
        self.game_over = False
        self.last_time = pygame.time.get_ticks()
        
        # NEW: Track if game has started (for bug hunter)
        self.game_started = False if game_mode == "bug_hunter" else True
        
        # BUG HUNTER MODE VARIABLES
        if self.game_mode == "bug_hunter":
            self.bug_hunter_setup()
        else:
            self.classic_setup()
        
        # Bonus food tracking (for classic mode)
        self.foods_eaten = 0
        self.bonus_active = False
        self.bonus_food = None
        self.bonus_timer = 0
        
        # Celebration particles
        self.particles = []

        # Name entry overlay (shown when a top score is reached)
        self.name_entry = None
        self.score_saved = False

        # Create UI buttons
        self.create_buttons()
        
        # Load fonts with emoji support
        self.load_fonts()
    
    def bug_hunter_setup(self):
        """Setup for Bug Hunter mode"""
        # Initialize variables
        self.current_level = 1
        self.bugs_fixed = 0
        self.total_score = 0
        self.wrong_tokens = 0
        self.max_wrong_tokens = 3    # Maximum wrong tokens allowed
        
        print(f"Starting Bug Hunter Mode - Level {self.current_level}")
        
        # Setup bug types list
        self.setup_bug_types()
        
        # Track which bugs have been used
        self.used_bugs = []
        
        # Setup first bug
        self.setup_next_bug()
        
        # Create snake - WITH REASONABLE SPEED FOR BUG HUNTER
        self.snake = Snake()
        self.snake.speed = 12.0  # FAST BUT MANAGEABLE
        
        # IMPORTANT: Stop snake from moving at start
        self.snake.direction = (0, 0)  # No direction initially
        self.snake.is_moving = False   # Not moving until first key press
        
        # Create tokens
        self.create_tokens()
    
    def setup_bug_types(self):
        """Define all bug types - 10 DIFFERENT BUGS"""
        self.bug_types = [
            # 1. Missing parentheses - FIXED
            {
                "id": 1,
                "buggy_code": 'print "Hello"',
                "fixed_code": 'print("Hello")',
                "tokens_needed": ["(", ")"],
                "hint": "Missing parentheses",
                "points": 100
            },
            # 2. Assignment vs comparison - FIXED
            {
                "id": 2,
                "buggy_code": 'if x = 5:',
                "fixed_code": 'if x == 5:',
                "tokens_needed": ["=", "="],
                "hint": "Use == for comparison",
                "points": 150
            },
            # 3. Missing colon - FIXED
            {
                "id": 3,
                "buggy_code": 'def hello()',
                "fixed_code": 'def hello():',
                "tokens_needed": [":"],
                "hint": "Function needs colon",
                "points": 120
            },
            # 4. Missing closing bracket - FIXED
            {
                "id": 4,
                "buggy_code": 'list = [1, 2, 3',
                "fixed_code": 'list = [1, 2, 3]',
                "tokens_needed": ["]"],
                "hint": "Missing closing bracket",
                "points": 100
            },
            # 5. Loop missing colon - FIXED
            {
                "id": 5,
                "buggy_code": 'while x < 10',
                "fixed_code": 'while x < 10:',
                "tokens_needed": [":"],
                "hint": "Loop needs colon",
                "points": 120
            },
            # 6. String concatenation - FIXED - UPDATED FOR CLARITY
            {
                "id": 6,
                "buggy_code": 'name = "John" + "Doe"',
                "fixed_code": 'name = "John " + "Doe"',
                "tokens_needed": ['" "'],
                "hint": "Need space between names",
                "points": 150
            },
            # 7. Incorrect indentation - FIXED
            {
                "id": 7,
                "buggy_code": 'if True:\nprint("Yes")',
                "fixed_code": 'if True:\n    print("Yes")',
                "tokens_needed": ["    "],
                "hint": "Indentation needed",
                "points": 130
            },
            # 8. Missing quotes - FIXED
            {
                "id": 8,
                "buggy_code": 'name = John',
                "fixed_code": 'name = "John"',
                "tokens_needed": ['"', '"'],
                "hint": "String needs quotes",
                "points": 110
            },
            # 9. Missing comma in list - FIXED
            {
                "id": 9,
                "buggy_code": 'nums = [1 2 3]',
                "fixed_code": 'nums = [1, 2, 3]',
                "tokens_needed": [",", ","],
                "hint": "Missing commas in list",
                "points": 120
            },
            # 10. Incorrect operator - FIXED
            {
                "id": 10,
                "buggy_code": 'result = 10 / 0',
                "fixed_code": 'result = 10 // 3',
                "tokens_needed": ["/", "/"],
                "hint": "Use // for integer division",
                "points": 140
            }
        ]
    
    def setup_next_bug(self):
        """Setup the next bug to fix - ENSURE ALL BUGS APPEAR"""
        
        # If we've used all bugs, reset the used list
        if len(self.used_bugs) >= len(self.bug_types):
            print("All bugs used! Resetting...")
            self.used_bugs = []
        
        # Find bugs that haven't been used recently
        available_bugs = [bug for bug in self.bug_types if bug["id"] not in self.used_bugs]
        
        # If all bugs have been used, use any bug
        if not available_bugs:
            available_bugs = self.bug_types
        
        # Pick a random bug from available ones
        bug_index = random.randint(0, len(available_bugs) - 1)
        self.current_bug = available_bugs[bug_index].copy()
        self.current_bug["tokens_collected"] = []
        
        # Mark this bug as used
        self.used_bugs.append(self.current_bug["id"])
        
        print(f"New bug (ID: {self.current_bug['id']}): {self.current_bug['buggy_code']}")
        print(f"Used bugs: {self.used_bugs}")
    
    def is_position_in_no_go_zone(self, x, y):
        """Check if a position is in the no-go zone (top-right stats area)"""
        # Convert grid position to pixel coordinates
        pixel_x = x * self.snake.cell_size
        pixel_y = y * self.snake.cell_size
        
        # Define the EXACT stats box area
        stats_box_rect = pygame.Rect(
            constants.SCREEN_WIDTH - 180,  # x position
            10,                            # y position
            170,                           # width
            150                            # height
        )
        
        # Check if the snake's cell overlaps with the stats box
        cell_rect = pygame.Rect(pixel_x, pixel_y, self.snake.cell_size, self.snake.cell_size)
        return stats_box_rect.colliderect(cell_rect)
    
    def create_tokens(self):
        """Create bug-fixing tokens for Bug Hunter mode"""
        self.tokens = []
        grid_width = constants.SCREEN_WIDTH // self.snake.cell_size
        grid_height = constants.SCREEN_HEIGHT // self.snake.cell_size
        
        # Create correct tokens - FIXED: Handle special cases
        for token in self.current_bug["tokens_needed"]:
            # Special case: if token is "=" but we need "==", we need TWO "=" tokens
            if token == "=" and self.current_bug["buggy_code"] == 'if x = 5:':
                # Create two "=" tokens for the == bug
                for _ in range(2):
                    while True:
                        x = random.randint(2, grid_width - 3)
                        y = random.randint(5, grid_height - 5)
                        
                        # Check if position is in no-go zone
                        if self.is_position_in_no_go_zone(x, y):
                            continue
                        
                        # Check not on snake
                        if (x, y) not in self.snake.body and not any(t["position"] == (x, y) for t in self.tokens):
                            self.tokens.append({
                                "token": "=",
                                "position": (x, y),
                                "collected": False,
                                "color": self.get_token_color("=")
                            })
                            break
            # Special case: if token is "/" but we need "//", we need TWO "/" tokens
            elif token == "/" and self.current_bug["buggy_code"] == 'result = 10 / 0':
                # Create two "/" tokens for the // bug
                for _ in range(2):
                    while True:
                        x = random.randint(2, grid_width - 3)
                        y = random.randint(5, grid_height - 5)
                        
                        # Check if position is in no-go zone
                        if self.is_position_in_no_go_zone(x, y):
                            continue
                        
                        # Check not on snake
                        if (x, y) not in self.snake.body and not any(t["position"] == (x, y) for t in self.tokens):
                            self.tokens.append({
                                "token": "/",
                                "position": (x, y),
                                "collected": False,
                                "color": self.get_token_color("/")
                            })
                            break
            # Special case: space token for string bug
            elif token == '" "' and self.current_bug["buggy_code"] == 'name = "John" + "Doe"':
                while True:
                    x = random.randint(2, grid_width - 3)
                    y = random.randint(5, grid_height - 5)
                    
                    # Check if position is in no-go zone
                    if self.is_position_in_no_go_zone(x, y):
                        continue
                    
                    # Check not on snake
                    if (x, y) not in self.snake.body and not any(t["position"] == (x, y) for t in self.tokens):
                        self.tokens.append({
                            "token": '" "',
                            "position": (x, y),
                            "collected": False,
                            "color": self.get_token_color('" "')
                        })
                        break
            # Special case: indentation (4 spaces) token
            elif token == "    ":
                while True:
                    x = random.randint(2, grid_width - 3)
                    y = random.randint(5, grid_height - 5)
                    
                    # Check if position is in no-go zone
                    if self.is_position_in_no_go_zone(x, y):
                        continue
                    
                    if (x, y) not in self.snake.body and not any(t["position"] == (x, y) for t in self.tokens):
                        self.tokens.append({
                            "token": "    ",
                            "position": (x, y),
                            "collected": False,
                            "color": self.get_token_color("    ")
                        })
                        break
            else:
                # Normal token creation
                while True:
                    x = random.randint(2, grid_width - 3)
                    y = random.randint(5, grid_height - 5)
                    
                    # Check if position is in no-go zone
                    if self.is_position_in_no_go_zone(x, y):
                        continue
                    
                    # Check not on snake
                    if (x, y) not in self.snake.body:
                        self.tokens.append({
                            "token": token,
                            "position": (x, y),
                            "collected": False,
                            "color": self.get_token_color(token)
                        })
                        break
        
        # Add some wrong tokens as distractors
        wrong_tokens = [":", "[", "]", '"', "'", "=", "==", "!=", "+", "-", "*", "/", "//", "%", "(", ")", "{", "}", ",", "    "]
        
        # Remove correct tokens from wrong tokens to avoid duplicates
        for token in self.current_bug["tokens_needed"]:
            if token in wrong_tokens:
                wrong_tokens.remove(token)
        
        for _ in range(3):
            if not wrong_tokens:  # If no wrong tokens available
                break
                
            token = random.choice(wrong_tokens)
            while True:
                x = random.randint(2, grid_width - 3)
                y = random.randint(5, grid_height - 5)
                
                # Check if position is in no-go zone
                if self.is_position_in_no_go_zone(x, y):
                    continue
                
                if (x, y) not in self.snake.body and not any(t["position"] == (x, y) for t in self.tokens):
                    self.tokens.append({
                        "token": token,
                        "position": (x, y),
                        "collected": False,
                        "color": self.get_token_color(token),
                        "is_wrong": True
                    })
                    break
    
    def get_token_color(self, token):
        """Get color for token type"""
        if token in ["(", ")", "[", "]", "{", "}"]:
            return (255, 200, 100)  # Yellow for brackets
        elif token in ["=", "==", "!=", "<", ">", "<=", ">=", "+", "-", "*", "/", "//", "%"]:
            return (100, 200, 255)  # Blue for operators
        elif token == ":":
            return (200, 100, 255)  # Purple for colon
        elif token in ['"', "'", '" "']:
            return (100, 255, 100)  # Green for quotes/strings
        elif token == "    ":
            return (150, 150, 150)  # Gray for indentation
        elif token == ",":
            return (255, 150, 100)  # Orange for comma
        else:
            return (255, 255, 255)  # White
    
    def check_token_collision(self):
        """Check if snake collected a token (Bug Hunter mode)"""
        head_pos = self.snake.get_head_position()
        
        for token in self.tokens:
            if not token["collected"] and head_pos == token["position"]:
                token["collected"] = True
                
                # Check if token is correct
                if "is_wrong" in token and token["is_wrong"]:
                    # Wrong token - penalty
                    self.snake.score = max(0, self.snake.score - 10)
                    self.wrong_tokens += 1
                    print(f"Wrong token! -10 points. Total wrong: {self.wrong_tokens}")
                    AudioManager.play("wrong")
                    
                    # Create red particles
                    self.create_particles(head_pos, (255, 50, 50))
                    
                    # END GAME IF TOO MANY WRONG TOKENS
                    if self.wrong_tokens >= self.max_wrong_tokens:
                        self.game_over = True
                        AudioManager.play("die")
                        print("Too many wrong tokens! Game Over!")
                    
                    return False
                
                # Check if token is needed for current bug
                if token["token"] in self.current_bug["tokens_needed"]:
                    self.current_bug["tokens_collected"].append(token["token"])
                    self.snake.score += 20
                    AudioManager.play("correct")
                    print(f"Correct token! +20 points")
                    
                    # Create green particles
                    self.create_particles(head_pos, (50, 255, 50))
                    
                    # Check if all tokens collected
                    if len(self.current_bug["tokens_collected"]) == len(self.current_bug["tokens_needed"]):
                        self.bug_fixed()
                    
                    return True
        
        return False
    
    def bug_fixed(self):
        """When a bug is completely fixed"""
        self.snake.score += self.current_bug["points"]
        self.bugs_fixed += 1
        self.total_score = self.snake.score
        
        print(f"Bug {self.current_bug['id']} fixed! +{self.current_bug['points']} points")
        print(f"Total bugs fixed: {self.bugs_fixed}")
        AudioManager.play("bug_fixed")
        
        # Create celebration particles
        head_pos = self.snake.get_head_position()
        self.create_celebration_particles(head_pos)
        
        # Grow snake
        for _ in range(2):  # Grow more for fixing bug
            self.snake.grow()
        
        # STOP SNAKE MOVEMENT FOR NEXT BUG
        self.snake.direction = (0, 0)  # Stop movement
        self.snake.is_moving = False   # Mark as not moving
        self.game_started = False      # Wait for player to press key
        
        # Setup next bug (DIFFERENT BUG)
        self.setup_next_bug()
        self.create_tokens()
        
        # Increase level every 3 bugs fixed
        if self.bugs_fixed % 3 == 0:
            self.current_level += 1
            print(f"Level up! Now at level {self.current_level}")
    
    def create_particles(self, position, color):
        """Create simple particles"""
        x, y = position
        pixel_x = x * self.snake.cell_size + self.snake.cell_size // 2
        pixel_y = y * self.snake.cell_size + self.snake.cell_size // 2
        
        for _ in range(10):
            angle = random.randint(0, 360)
            speed = random.uniform(1, 3)
            self.particles.append({
                'x': pixel_x,
                'y': pixel_y,
                'vx': pygame.math.Vector2(1, 0).rotate(angle).x * speed,
                'vy': pygame.math.Vector2(1, 0).rotate(angle).y * speed,
                'color': color,
                'size': random.randint(2, 4),
                'life': random.randint(20, 40)
            })
    
    def load_fonts(self):
        """Load fonts that support emojis - SMALLER FONTS"""
        emoji_font_paths = [
            "C:/Windows/Fonts/seguiemj.ttf",
            "C:/Windows/Fonts/segoeuiemoji.ttf",
            "/System/Library/Fonts/Apple Color Emoji.ttc",
            "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
            "fonts/NotoColorEmoji.ttf",
        ]
        
        fallback_font = "Arial"
        emoji_font = None
        
        for path in emoji_font_paths:
            if os.path.exists(path):
                try:
                    emoji_font = path
                    break
                except:
                    continue
        
        if emoji_font:
            try:
                # SMALLER FONT SIZES
                self.score_font = pygame.font.Font(emoji_font, 24)
                self.message_font = pygame.font.Font(emoji_font, 18)
                self.gameover_font = pygame.font.Font(emoji_font, 48)
                self.big_font = pygame.font.Font(emoji_font, 56)
                self.stats_font = pygame.font.Font(emoji_font, 18)
            except:
                # SMALLER FALLBACK FONTS
                self.score_font = pygame.font.SysFont(fallback_font, 24, bold=True)
                self.message_font = pygame.font.SysFont(fallback_font, 18)
                self.gameover_font = pygame.font.SysFont(fallback_font, 48, bold=True)
                self.big_font = pygame.font.SysFont(fallback_font, 56, bold=True)
                self.stats_font = pygame.font.SysFont(fallback_font, 18)
        else:
            # SMALLER DEFAULT FONTS
            self.score_font = pygame.font.SysFont(fallback_font, 24, bold=True)
            self.message_font = pygame.font.SysFont(fallback_font, 18)
            self.gameover_font = pygame.font.SysFont(fallback_font, 48, bold=True)
            self.big_font = pygame.font.SysFont(fallback_font, 56, bold=True)
            self.stats_font = pygame.font.SysFont(fallback_font, 18)
    
    def create_buttons(self):
        """Create UI buttons - with small red X button for quit"""
        # Small red X button at top-right corner
        self.quit_button = Button(
            constants.SCREEN_WIDTH - 45,  # Right aligned
            10,                           # Top aligned
            35, 35,                       # Small square button
            "X",                          # X symbol
            lambda: self.screen_manager.switch_to("mode_select"),
            font_size=24,
            color=(200, 60, 60),          # Red color
            hover_color=(255, 100, 100)   # Lighter red on hover
        )
        
        # Game over buttons (remain in the center)
        self.restart_button = Button(
            constants.CENTER_X - 115,
            500,
            100, 40,
            "🔄 RESTART",
            self.restart_game,
            font_size=20
        )
        
        self.quit_game_button = Button(
            constants.CENTER_X + 15,
            500,
            100, 40,
            "🚪 QUIT",
            lambda: self.screen_manager.switch_to("mode_select"),
            font_size=20
        )
    
    def create_bonus_food(self):
        """Create special bonus food"""
        grid_width = constants.SCREEN_WIDTH // self.snake.cell_size
        grid_height = constants.SCREEN_HEIGHT // self.snake.cell_size
        
        self.bonus_food = (
            pygame.time.get_ticks() % (grid_width - 10) + 5,
            pygame.time.get_ticks() % (grid_height - 10) + 5
        )
        self.bonus_active = True
        self.bonus_timer = 300
    
    def draw_bonus_food(self, surface):
        """Draw bonus food (flashing star)"""
        if not self.bonus_active:
            return
        
        x, y = self.bonus_food
        pixel_x = x * self.snake.cell_size
        pixel_y = y * self.snake.cell_size
        
        flash = (pygame.time.get_ticks() // 200) % 2
        color = (255, 215, 0) if flash else (255, 255, 100)
        
        center_x = pixel_x + self.snake.cell_size // 2
        center_y = pixel_y + self.snake.cell_size // 2
        size = self.snake.cell_size // 2
        
        points = []
        for i in range(10):
            angle = i * 3.14159 / 5 - 3.14159 / 2
            radius = size if i % 2 == 0 else size // 2
            points.append((
                center_x + radius * pygame.math.Vector2(1, 0).rotate(angle * 180 / 3.14159).x,
                center_y + radius * pygame.math.Vector2(1, 0).rotate(angle * 180 / 3.14159).y
            ))
        
        pygame.draw.polygon(surface, color, points)
        pygame.draw.circle(surface, (255, 255, 100, 50), 
                          (center_x, center_y), size + 5)
    
    def check_bonus_collision(self):
        """Check if snake ate bonus food"""
        if not self.bonus_active:
            return False
        
        head_pos = self.snake.get_head_position()
        if head_pos == self.bonus_food:
            self.snake.score += 50
            for _ in range(3):
                self.snake.grow()
            
            self.create_celebration_particles(self.bonus_food)
            
            self.bonus_active = False
            self.foods_eaten = 0
            return True
        return False
    
    def create_celebration_particles(self, position):
        """Create particles for celebrations"""
        x, y = position
        pixel_x = x * self.snake.cell_size + self.snake.cell_size // 2
        pixel_y = y * self.snake.cell_size + self.snake.cell_size // 2
        
        for _ in range(30):
            angle = pygame.time.get_ticks() % 360
            speed = 2 + (pygame.time.get_ticks() % 10) / 5
            self.particles.append({
                'x': pixel_x,
                'y': pixel_y,
                'vx': pygame.math.Vector2(1, 0).rotate(angle).x * speed,
                'vy': pygame.math.Vector2(1, 0).rotate(angle).y * speed,
                'color': (
                    pygame.time.get_ticks() % 155 + 100,
                    pygame.time.get_ticks() % 155 + 100,
                    pygame.time.get_ticks() % 155 + 100
                ),
                'size': 3 + (pygame.time.get_ticks() % 5),
                'life': 40 + (pygame.time.get_ticks() % 20)
            })
    
    def update_particles(self):
        """Update particle positions"""
        for p in self.particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.1
            p['life'] -= 1
            
            if p['life'] <= 0:
                self.particles.remove(p)
    
    def draw_particles(self, surface):
        """Draw particles"""
        for p in self.particles:
            pygame.draw.circle(surface, p['color'], 
                             (int(p['x']), int(p['y'])), p['size'])
    
    def restart_game(self):
        """Restart the game"""
        self.game_over = False
        self.last_time = pygame.time.get_ticks()
        self.particles = []
        self.name_entry = None
        self.score_saved = False
        
        # Reset game started flag for bug hunter
        self.game_started = False if self.game_mode == "bug_hunter" else True
        
        if self.game_mode == "bug_hunter":
            self.bug_hunter_setup()
        else:
            self.classic_setup()
            self.foods_eaten = 0
            self.bonus_active = False
    
    def handle_event(self, event):
        """Handle events"""
        self.quit_button.handle_event(event)

        # If name entry overlay is active, route all input there
        if self.name_entry and not self.name_entry.done:
            self.name_entry.handle_event(event)
            return

        if self.game_over:
            self.restart_button.handle_event(event)
            self.quit_game_button.handle_event(event)
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.screen_manager.switch_to("mode_select")
            elif event.key == pygame.K_r:
                self.restart_game()
            elif event.key == pygame.K_SPACE and self.game_over:
                self.restart_game()
            
            if not self.game_over:
                # FOR BUG HUNTER: Start game on first arrow key press (FOR EACH NEW BUG)
                if self.game_mode == "bug_hunter" and not self.game_started:
                    if event.key in [pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT,
                                    pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d]:
                        self.game_started = True
                        # Set initial direction based on first key press
                        if event.key == pygame.K_UP or event.key == pygame.K_w:
                            self.snake.direction = (0, -1)
                        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                            self.snake.direction = (0, 1)
                        elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                            self.snake.direction = (-1, 0)
                        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                            self.snake.direction = (1, 0)
                        # Also mark snake as moving
                        self.snake.is_moving = True
                
                # Normal direction changes (after game has started)
                if self.game_started or self.game_mode == "classic":
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.snake.change_direction((0, -1))
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.snake.change_direction((0, 1))
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        self.snake.change_direction((-1, 0))
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        self.snake.change_direction((1, 0))
    
    def update(self):
        """Update game"""
        self.quit_button.update()
        self.update_particles()

        # Handle name entry overlay completion
        if self.name_entry:
            self.name_entry.update()
            if self.name_entry.done and not self.score_saved:
                mode = self.game_mode if self.game_mode == "bug_hunter" else "classic"
                score = self.snake.score
                add_score(mode, self.name_entry.player_name, score)
                self.score_saved = True
            return   # freeze game updates while overlay is open

        if self.game_mode == "bug_hunter":
            self.update_bug_hunter()
        else:
            self.update_classic()

        # Trigger name entry the first frame game_over becomes True
        if self.game_over and not self.score_saved and self.name_entry is None:
            mode = self.game_mode if self.game_mode == "bug_hunter" else "classic"
            score = self.snake.score
            if qualifies(mode, score):
                from game.screens.leaderboard import load_leaderboard
                entries = load_leaderboard().get(mode, [])
                # Estimate rank
                rank = sum(1 for e in entries if e["score"] >= score) + 1
                self.name_entry = NameEntryOverlay(score, max(1, rank))
            else:
                self.score_saved = True   # no overlay needed

        if self.game_over:
            self.restart_button.update()
            self.quit_game_button.update()
            return
    
    def update_bug_hunter(self):
        """Update Bug Hunter mode - Stats box acts as wall"""
        if self.game_over:
            return
            
        current_time = pygame.time.get_ticks()
        delta_time = (current_time - self.last_time) / 1000.0
        self.last_time = current_time
        
        # Only update snake if game has started
        if self.game_started:
            self.snake.update(delta_time)
            
            # Check if ANY snake segment entered the stats box (GAME OVER)
            for segment in self.snake.body:
                if self.is_position_in_no_go_zone(segment[0], segment[1]):
                    self.game_over = True
                    head_pos = self.snake.get_head_position()
                    self.create_celebration_particles(head_pos)
                    print("Game Over - Snake entered stats area!")
                    return
            
            # Check token collision
            self.check_token_collision()
        
        # Check collisions (only if game not already over and has started)
        if not self.game_over and self.game_started:
            grid_width = constants.SCREEN_WIDTH // self.snake.cell_size
            grid_height = constants.SCREEN_HEIGHT // self.snake.cell_size
            
            if self.snake.check_wall_collision(grid_width, grid_height):
                self.game_over = True
                head_pos = self.snake.get_head_position()
                self.create_celebration_particles(head_pos)
            
            if not self.snake.is_alive:
                self.game_over = True
                head_pos = self.snake.get_head_position()
                self.create_celebration_particles(head_pos)
    
    def update_classic(self):
        """Update Classic Snake mode"""
        if self.game_over:
            return
            
        current_time = pygame.time.get_ticks()
        delta_time = (current_time - self.last_time) / 1000.0
        self.last_time = current_time
        
        self.snake.update(delta_time)
        
        if self.snake.check_collision_with_food(self.food.get_position()):
            self.snake.grow()
            self.food.generate_new_position(self.snake.body)
            self.foods_eaten += 1
            AudioManager.play("eat")
            
            if self.foods_eaten >= 3:
                self.create_bonus_food()
                self.foods_eaten = 0
        
        if self.check_bonus_collision():
            AudioManager.play("bonus")
        
        grid_width = constants.SCREEN_WIDTH // self.snake.cell_size
        grid_height = constants.SCREEN_HEIGHT // self.snake.cell_size
        
        if self.snake.check_wall_collision(grid_width, grid_height):
            self.game_over = True
            AudioManager.play("die")
            head_pos = self.snake.get_head_position()
            self.create_celebration_particles(head_pos)
        
        if not self.snake.is_alive:
            self.game_over = True
            AudioManager.play("die")
            head_pos = self.snake.get_head_position()
            self.create_celebration_particles(head_pos)
    
    def draw(self, surface):
        """Draw game - FIXED DRAWING ORDER"""
        surface.fill(constants.COLORS["BACKGROUND"])
        
        # Draw grid (background)
        for x in range(0, constants.SCREEN_WIDTH, self.snake.cell_size * 2):
            pygame.draw.line(surface, (50, 50, 70), 
                           (x, 0), (x, constants.SCREEN_HEIGHT), 1)
        for y in range(0, constants.SCREEN_HEIGHT, self.snake.cell_size * 2):
            pygame.draw.line(surface, (50, 50, 70),
                           (0, y), (constants.SCREEN_WIDTH, y), 1)
        
        # Draw game content based on mode
        if self.game_mode == "bug_hunter":
            self.draw_bug_hunter(surface)
        else:
            self.draw_classic(surface)
        
        # Draw particles (effects)
        self.draw_particles(surface)
        
        # Draw X button (on top of everything but under game over)
        if not self.game_over:
            self.quit_button.draw(surface)
        
        # Draw game over screen (on top of everything)
        if self.game_over and (self.name_entry is None or self.name_entry.done):
            self.draw_game_over(surface)

        # Draw name entry overlay (topmost layer)
        if self.name_entry and not self.name_entry.done:
            self.name_entry.draw(surface)
    
    def draw_bug_hunter(self, surface):
        """Draw Bug Hunter mode - FIXED DRAWING ORDER"""
        # Draw snake FIRST (background)
        self.snake.draw(surface)
        
        # Draw tokens (these should be on top of snake)
        for token in self.tokens:
            if not token["collected"]:
                x, y = token["position"]
                pixel_x = x * self.snake.cell_size
                pixel_y = y * self.snake.cell_size
                rect = pygame.Rect(pixel_x, pixel_y, 
                                 self.snake.cell_size, self.snake.cell_size)
                
                pygame.draw.rect(surface, token["color"], rect, border_radius=5)
                pygame.draw.rect(surface, (255, 255, 255), rect, 2, border_radius=5)
                
                # SMALLER TOKEN TEXT
                font = pygame.font.Font(None, 18)
                # Handle special tokens
                display_text = token["token"]
                if display_text == "    ":
                    display_text = "INDENT"
                elif display_text == '" "':
                    display_text = 'SPACE'
                    
                text = font.render(display_text, True, (0, 0, 0))
                text_rect = text.get_rect(center=rect.center)
                surface.blit(text, text_rect)
        
        # Draw code display (on top of tokens)
        self.draw_code_display(surface)
        
        # Show "Press arrow keys to start" message when snake is static
        if not self.game_started and not self.game_over:
            start_font = pygame.font.Font(None, 24)
            start_text = start_font.render("Press arrow keys to start moving", True, (200, 200, 255))
            text_rect = start_text.get_rect(center=(constants.CENTER_X, constants.SCREEN_HEIGHT - 40))
            surface.blit(start_text, text_rect)
        
        # Draw Bug Hunter stats (on top of everything)
        self.draw_bug_hunter_stats(surface)
    
    def draw_code_display(self, surface):
        """Draw the buggy/fixed code display - SHOW PROGRESS"""
        # Code background
        code_bg = pygame.Rect(40, 15, constants.SCREEN_WIDTH - 80, 90)
        pygame.draw.rect(surface, (20, 20, 40), code_bg, border_radius=10)
        pygame.draw.rect(surface, (120, 120, 180), code_bg, 3, border_radius=10)
        
        # Fonts
        code_font = pygame.font.Font(None, 26)
        hint_font = pygame.font.Font(None, 18)
        
        # Buggy code - always show the bug
        buggy_text = code_font.render("BUG: " + self.current_bug["buggy_code"], 
                                     True, (255, 150, 150))
        surface.blit(buggy_text, (50, 25))
        
        # Show FIX with collected tokens
        fix_display = self.get_fix_display_with_progress()
        
        tokens_collected = len(self.current_bug["tokens_collected"])
        tokens_needed = len(self.current_bug["tokens_needed"])
        
        # Color based on completion
        if tokens_collected == tokens_needed:
            code_color = (150, 255, 150)  # Green when complete
        elif tokens_collected > 0:
            code_color = (255, 255, 150)  # Yellow while in progress
        else:
            code_color = (200, 200, 200)  # Gray when empty
        
        fix_text = code_font.render("FIX: " + fix_display, 
                                   True, code_color)
        surface.blit(fix_text, (50, 55))
        
        # Hint
        hint_text = hint_font.render("Hint: " + self.current_bug["hint"], 
                                   True, (200, 220, 255))
        surface.blit(hint_text, (50, 85))
    
    def get_fix_display_with_progress(self):
        """Generate a fix display that shows progress"""
        tokens_collected = len(self.current_bug["tokens_collected"])
        tokens_needed = len(self.current_bug["tokens_needed"])
        buggy_code = self.current_bug["buggy_code"]
        fixed_code = self.current_bug["fixed_code"]
        
        if tokens_collected == 0:
            # Show what tokens are needed - ALWAYS SHOW THE ACTUAL FIX
            return fixed_code
        elif tokens_collected == tokens_needed:
            # Show complete fix
            return fixed_code
        else:
            # Show partial progress
            return self.show_partial_progress()
    
    def show_partial_progress(self):
        """Show partial progress with some tokens collected"""
        buggy_code = self.current_bug["buggy_code"]
        collected = self.current_bug["tokens_collected"]
        needed = self.current_bug["tokens_needed"]
        fixed_code = self.current_bug["fixed_code"]
        
        # Special handling for the comparison bug
        if buggy_code == 'if x = 5:':
            if len(collected) == 1:
                return 'if x =? 5:'  # One = collected, need another
            elif len(collected) == 2:
                return fixed_code  # Complete
            else:
                return fixed_code  # Show the fix as guide
        
        # Special handling for the integer division bug
        elif buggy_code == 'result = 10 / 0':
            if len(collected) == 1:
                return 'result = 10 /? 3'  # One / collected, need another
            elif len(collected) == 2:
                return fixed_code  # Complete
            else:
                return fixed_code  # Show the fix as guide
        
        # Special handling for the parentheses bug
        elif buggy_code == 'print "Hello"':
            if len(collected) == 1:
                if collected[0] == "(":
                    return 'print(?"Hello")'  # First parenthesis collected
                else:
                    return 'print("Hello"?)'  # Second parenthesis collected
            elif len(collected) == 2:
                return fixed_code  # Complete
            else:
                return fixed_code  # Show the fix as guide
        
        # Special handling for the quotes bug
        elif buggy_code == 'name = John':
            if len(collected) == 1:
                return 'name = "John?'  # One quote collected
            elif len(collected) == 2:
                return fixed_code  # Complete
            else:
                return fixed_code  # Show the fix as guide
        
        # Special handling for the comma bug
        elif buggy_code == 'nums = [1 2 3]':
            if len(collected) == 1:
                return 'nums = [1,2 3]'  # One comma collected
            elif len(collected) == 2:
                return fixed_code  # Complete
            else:
                return fixed_code  # Show the fix as guide
        
        # Special handling for the space bug
        elif buggy_code == 'name = "John" + "Doe"':
            if len(collected) == 1:
                return 'name = "John " + "Doe"'  # Space collected
            else:
                return fixed_code  # Show the fix as guide
        
        # Special handling for the indentation bug
        elif buggy_code == 'if True:\nprint("Yes")':
            if len(collected) == 1:
                return 'if True:\n    print("Yes")'  # Indentation collected
            else:
                return fixed_code  # Show the fix as guide
        
        # For other bugs, show the fixed code as progress
        else:
            if len(collected) == len(needed):
                return fixed_code
            else:
                # For single-token bugs, show fixed code
                return fixed_code
    
    def draw_bug_hunter_stats(self, surface):
        """Draw Bug Hunter specific stats - CLEAN ALIGNMENT"""
        # Position in top-right corner
        x_pos = constants.SCREEN_WIDTH - 160
        y_start = 20
        
        # Draw a clean background box for stats
        stats_bg = pygame.Rect(x_pos - 10, y_start - 5, 150, 130)
        pygame.draw.rect(surface, (30, 30, 50), stats_bg, border_radius=8)
        pygame.draw.rect(surface, (80, 80, 120), stats_bg, 2, border_radius=8)
        
        # Level with proper alignment
        level_label = self.stats_font.render("LEVEL", True, (150, 150, 200))
        surface.blit(level_label, (x_pos, y_start))
        level_value = self.stats_font.render(f"{self.current_level}", True, (100, 200, 255))
        surface.blit(level_value, (x_pos + 80, y_start))
        
        # Bugs fixed
        bugs_label = self.stats_font.render("BUGS", True, (150, 150, 200))
        surface.blit(bugs_label, (x_pos, y_start + 25))
        bugs_value = self.stats_font.render(f"{self.bugs_fixed}", True, (100, 255, 100))
        surface.blit(bugs_value, (x_pos + 80, y_start + 25))
        
        # Wrong tokens
        wrong_label = self.stats_font.render("WRONG", True, (150, 150, 200))
        surface.blit(wrong_label, (x_pos, y_start + 50))
        wrong_value = self.stats_font.render(f"{self.wrong_tokens}/{self.max_wrong_tokens}", True, (255, 100, 100))
        surface.blit(wrong_value, (x_pos + 80, y_start + 50))
        
        # Length
        length_label = self.stats_font.render("LENGTH", True, (150, 150, 200))
        surface.blit(length_label, (x_pos, y_start + 75))
        length_value = self.stats_font.render(f"{self.snake.get_length()}", True, constants.COLORS["SECONDARY"])
        surface.blit(length_value, (x_pos + 80, y_start + 75))
        
        # Bug ID
        bug_label = self.stats_font.render("BUG #", True, (150, 150, 200))
        surface.blit(bug_label, (x_pos, y_start + 100))
        bug_value = self.stats_font.render(f"{self.current_bug['id']}", True, (255, 255, 100))
        surface.blit(bug_value, (x_pos + 80, y_start + 100))
    
    def draw_classic(self, surface):
        """Draw Classic Snake mode"""
        self.food.draw(surface)
        self.draw_bonus_food(surface)
        self.snake.draw(surface)
        
        score_text = self.score_font.render(
            f"SCORE: {self.snake.score}",
            True, constants.COLORS["PRIMARY"]
        )
        surface.blit(score_text, (constants.SCREEN_WIDTH - 200, 25))
        
        length_text = self.message_font.render(
            f"Length: {self.snake.get_length()}",
            True, constants.COLORS["SECONDARY"]
        )
        surface.blit(length_text, (constants.SCREEN_WIDTH - 200, 55))
        
        if self.bonus_active:
            bonus_text = self.message_font.render(
                "⭐ BONUS!",
                True, (255, 215, 0)
            )
            surface.blit(bonus_text, (constants.SCREEN_WIDTH - 200, 85))
    
    def draw_game_over(self, surface):
        """Draw ORIGINAL game over screen WITH EMOJIS"""
        overlay = pygame.Surface((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT), 
                               pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        panel_width = 500
        panel_height = 350
        panel_x = constants.CENTER_X - panel_width // 2
        panel_y = constants.CENTER_Y - panel_height // 2 - 50
        
        panel = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(surface, (30, 30, 50), panel, border_radius=20)
        pygame.draw.rect(surface, constants.COLORS["PRIMARY"], panel, 4, border_radius=20)
        
        if self.bugs_fixed == 0:
            message = "Nice try! Keep practicing! 💪"
            emoji = "😊"
        elif self.bugs_fixed < 3:
            message = "Good job! You're improving! 🚀"
            emoji = "👍"
        else:
            message = "Excellent! You're a snake master! 🏆"
            emoji = "🎯"
        
        # GAME OVER TEXT
        game_over_text = self.gameover_font.render(f"GAME OVER {emoji}", True, (255, 80, 80))
        game_over_rect = game_over_text.get_rect(
            center=(constants.CENTER_X, panel_y + 80)
        )
        surface.blit(game_over_text, game_over_rect)
        
        # MESSAGE TEXT
        message_text = self.message_font.render(message, True, (255, 255, 200))
        message_rect = message_text.get_rect(
            center=(constants.CENTER_X, panel_y + 140)
        )
        surface.blit(message_text, message_rect)
        
        stats_bg = pygame.Rect(panel_x + 50, panel_y + 170, panel_width - 100, 90)
        pygame.draw.rect(surface, (40, 40, 70), stats_bg, border_radius=15)
        
        if self.game_mode == "bug_hunter":
            # SCORE TEXT
            score_text = self.score_font.render(
                f"🏆 BUGS FIXED: {self.bugs_fixed}",
                True, constants.COLORS["ACCENT"]
            )
            score_rect = score_text.get_rect(
                center=(constants.CENTER_X, panel_y + 190)
            )
            surface.blit(score_text, score_rect)
            
            # LEVEL TEXT
            level_text = self.score_font.render(
                f"📈 LEVEL: {self.current_level}",
                True, constants.COLORS["SECONDARY"]
            )
            level_rect = level_text.get_rect(
                center=(constants.CENTER_X, panel_y + 230)
            )
            surface.blit(level_text, level_rect)
        else:
            # SCORE TEXT
            score_text = self.score_font.render(
                f"🏆 FINAL SCORE: {self.snake.score}",
                True, constants.COLORS["ACCENT"]
            )
            score_rect = score_text.get_rect(
                center=(constants.CENTER_X, panel_y + 190)
            )
            surface.blit(score_text, score_rect)
            
            # LENGTH TEXT
            length_text = self.score_font.render(
                f"🐍 MAX LENGTH: {self.snake.get_length()}",
                True, constants.COLORS["SECONDARY"]
            )
            length_rect = length_text.get_rect(
                center=(constants.CENTER_X, panel_y + 230)
            )
            surface.blit(length_text, length_rect)
        
        self.restart_button.draw(surface)
        self.quit_game_button.draw(surface)
        
        # TIP TEXT
        tip_text = self.message_font.render(
            "Press SPACE to quickly restart",
            True, (150, 200, 255)
        )
        tip_rect = tip_text.get_rect(
            center=(constants.CENTER_X, panel_y + 310)
        )
        surface.blit(tip_text, tip_rect)