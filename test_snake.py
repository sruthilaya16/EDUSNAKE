"""
Test snake class
"""

import pygame
import sys
sys.path.insert(0, '.')

from game.snake import Snake
import constants

# Initialize Pygame
pygame.init()
screen = pygame.display.set_mode((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT))
clock = pygame.time.Clock()

# Create snake
snake = Snake()

# Test loop
running = True
last_time = pygame.time.get_ticks()

while running:
    current_time = pygame.time.get_ticks()
    delta_time = (current_time - last_time) / 1000.0  # Convert to seconds
    last_time = current_time
    
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                snake.change_direction((0, -1))
            elif event.key == pygame.K_DOWN:
                snake.change_direction((0, 1))
            elif event.key == pygame.K_LEFT:
                snake.change_direction((-1, 0))
            elif event.key == pygame.K_RIGHT:
                snake.change_direction((1, 0))
            elif event.key == pygame.K_g:
                snake.grow()  # Test growth
    
    # Update snake
    snake.update(delta_time)
    
    # Draw
    screen.fill(constants.COLORS["BACKGROUND"])
    snake.draw(screen)
    
    # Draw grid (for debugging)
    for x in range(0, constants.SCREEN_WIDTH, snake.cell_size):
        pygame.draw.line(screen, (40, 40, 60), (x, 0), (x, constants.SCREEN_HEIGHT), 1)
    for y in range(0, constants.SCREEN_HEIGHT, snake.cell_size):
        pygame.draw.line(screen, (40, 40, 60), (0, y), (constants.SCREEN_WIDTH, y), 1)
    
    # Draw score
    font = pygame.font.SysFont(None, 36)
    score_text = font.render(f"Score: {snake.score} | Length: {snake.get_length()}", 
                           True, (255, 255, 255))
    screen.blit(score_text, (10, 10))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()