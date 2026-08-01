"""
Snake class for EduSnake
"""

import pygame
import constants

class Snake:
    def __init__(self, grid_size=20):
        self.cell_size = 25
        
        # Initial snake position
        start_x = constants.SCREEN_WIDTH // 2 // self.cell_size
        start_y = constants.SCREEN_HEIGHT // 2 // self.cell_size
        
        # Snake body
        self.body = [
            (start_x - 2, start_y),
            (start_x - 1, start_y),
            (start_x, start_y)
        ]
        
        # Movement direction
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        
        # Snake properties
        self.grow_pending = 0
        self.is_alive = True
        self.score = 0
        self.speed = 10
        self.move_timer = 0
        
        # Colors
        self.head_color = constants.COLORS["ACCENT"]
        self.body_color = constants.COLORS["PRIMARY"]
        self.eye_color = (255, 255, 255)
    
    def change_direction(self, new_direction):
        if (new_direction[0] != -self.direction[0] or 
            new_direction[1] != -self.direction[1]):
            self.next_direction = new_direction
    
    def update(self, delta_time):
        self.move_timer += delta_time
        move_interval = 1.0 / self.speed
        
        if self.move_timer >= move_interval:
            self.move_timer = 0
            self.direction = self.next_direction
            
            head_x, head_y = self.body[-1]
            dx, dy = self.direction
            new_head = (head_x + dx, head_y + dy)
            
            if new_head in self.body:
                self.is_alive = False
                return
            
            self.body.append(new_head)
            
            if self.grow_pending > 0:
                self.grow_pending -= 1
                self.score += 10
            else:
                self.body.pop(0)
    
    def grow(self):
        self.grow_pending += 1
        self.speed = min(self.speed + 0.2, 20)
    
    def move_one_step(self):
        if not self.is_alive:
            return
        
        self.direction = self.next_direction
        head_x, head_y = self.body[-1]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)
        
        if new_head in self.body:
            self.is_alive = False
            return
        
        self.body.append(new_head)
        
        if self.grow_pending > 0:
            self.grow_pending -= 1
            self.score += 10
        else:
            self.body.pop(0)
    
    def check_self_collision(self):
        head = self.body[-1]
        if head in self.body[:-1]:
            self.is_alive = False
            return True
        return False
    
    def check_collision_with_food(self, food_position):
        return self.body[-1] == food_position
    
    def check_wall_collision(self, grid_width, grid_height):
        head_x, head_y = self.body[-1]
        if (head_x < 0 or head_x >= grid_width or
            head_y < 0 or head_y >= grid_height):
            self.is_alive = False
            return True
        return False
    
    def get_head_position(self):
        return self.body[-1]
    
    def get_length(self):
        return len(self.body)
    
    def draw(self, surface):
        for i, (x, y) in enumerate(self.body):
            pixel_x = x * self.cell_size
            pixel_y = y * self.cell_size
            rect = pygame.Rect(pixel_x, pixel_y, self.cell_size - 1, self.cell_size - 1)
            
            if i == len(self.body) - 1:
                color = self.head_color
            else:
                darken = max(0, 20 * (len(self.body) - i - 1) // len(self.body))
                color = (
                    max(0, self.body_color[0] - darken),
                    max(0, self.body_color[1] - darken),
                    max(0, self.body_color[2] - darken)
                )
            
            pygame.draw.rect(surface, color, rect, border_radius=5)
            
            if i == len(self.body) - 1:
                eye_size = self.cell_size // 5
                dx, dy = self.direction
                
                left_eye_x = pixel_x + self.cell_size // 3
                left_eye_y = pixel_y + self.cell_size // 3
                right_eye_x = pixel_x + 2 * self.cell_size // 3
                right_eye_y = pixel_y + self.cell_size // 3
                
                if dx == 1:
                    left_eye_x = pixel_x + 2 * self.cell_size // 3
                    right_eye_x = pixel_x + 2 * self.cell_size // 3
                    left_eye_y = pixel_y + self.cell_size // 3
                    right_eye_y = pixel_y + 2 * self.cell_size // 3
                elif dx == -1:
                    left_eye_x = pixel_x + self.cell_size // 3
                    right_eye_x = pixel_x + self.cell_size // 3
                    left_eye_y = pixel_y + self.cell_size // 3
                    right_eye_y = pixel_y + 2 * self.cell_size // 3
                elif dy == 1:
                    left_eye_y = pixel_y + 2 * self.cell_size // 3
                    right_eye_y = pixel_y + 2 * self.cell_size // 3
                elif dy == -1:
                    left_eye_y = pixel_y + self.cell_size // 3
                    right_eye_y = pixel_y + self.cell_size // 3
                
                pygame.draw.circle(surface, self.eye_color, (left_eye_x, left_eye_y), eye_size)
                pygame.draw.circle(surface, self.eye_color, (right_eye_x, right_eye_y), eye_size)