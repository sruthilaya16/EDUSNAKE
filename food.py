"""
Food class for EduSnake
"""

import pygame
import random
import constants

class Food:
    def __init__(self, grid_width, grid_height, cell_size=25):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.cell_size = cell_size
        
        # Food properties
        self.position = (0, 0)
        self.color = constants.COLORS["SECONDARY"]  # Yellow
        self.is_special = False
        self.points = 10
        
        # Generate initial food
        self.generate_new_position()
    
    def generate_new_position(self, snake_body=None):
        """Generate random food position, avoiding snake"""
        if snake_body is None:
            snake_body = []
        
        attempts = 0
        max_attempts = 100
        
        while attempts < max_attempts:
            x = random.randint(0, self.grid_width - 1)
            y = random.randint(0, self.grid_height - 1)
            
            # Check if position is not on snake
            if (x, y) not in snake_body:
                self.position = (x, y)
                
                # 10% chance for special food
                if random.random() < 0.1:
                    self.is_special = True
                    self.color = (255, 100, 100)  # Red
                    self.points = 30
                else:
                    self.is_special = False
                    self.color = constants.COLORS["SECONDARY"]  # Yellow
                    self.points = 10
                
                return True
            
            attempts += 1
        
        # Fallback: use first available position
        for x in range(self.grid_width):
            for y in range(self.grid_height):
                if (x, y) not in snake_body:
                    self.position = (x, y)
                    self.is_special = False
                    self.color = constants.COLORS["SECONDARY"]
                    self.points = 10
                    return True
        
        return False  # No available positions
    
    def draw(self, surface):
        """Draw food on screen"""
        x, y = self.position
        pixel_x = x * self.cell_size
        pixel_y = y * self.cell_size
        
        # Draw food (apple shape or circle)
        if self.is_special:
            # Special food: red apple with stem
            pygame.draw.circle(surface, self.color,
                             (pixel_x + self.cell_size//2, pixel_y + self.cell_size//2),
                             self.cell_size//2 - 2)
            
            # Stem
            stem_rect = pygame.Rect(
                pixel_x + self.cell_size//2 - 1,
                pixel_y + 2,
                3, self.cell_size//4
            )
            pygame.draw.rect(surface, (100, 70, 30), stem_rect)
            
            # Leaf
            leaf_points = [
                (pixel_x + self.cell_size//2 + 3, pixel_y + 5),
                (pixel_x + self.cell_size//2 + 10, pixel_y + 2),
                (pixel_x + self.cell_size//2 + 8, pixel_y + 8)
            ]
            pygame.draw.polygon(surface, (100, 200, 100), leaf_points)
        else:
            # Normal food: yellow apple
            pygame.draw.circle(surface, self.color,
                             (pixel_x + self.cell_size//2, pixel_y + self.cell_size//2),
                             self.cell_size//2 - 2)
            
            # Simple stem
            stem_start = (pixel_x + self.cell_size//2, pixel_y + 3)
            stem_end = (pixel_x + self.cell_size//2, pixel_y + self.cell_size//4)
            pygame.draw.line(surface, (100, 70, 30), stem_start, stem_end, 2)
    
    def get_position(self):
        """Get current food position"""
        return self.position