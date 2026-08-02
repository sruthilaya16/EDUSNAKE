"""
Test snake with food
"""

import pygame
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Initialize
pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()

# Colors
COLORS = {
    "BACKGROUND": (30, 30, 46),
    "PRIMARY": (79, 195, 247),
    "ACCENT": (129, 199, 132),
    "SECONDARY": (255, 213, 79),
}

# Import and create game objects
try:
    from game.snake import Snake
    from game.food import Food
    
    # Create snake
    snake = Snake()
    
    # Calculate grid dimensions
    grid_width = 1280 // snake.cell_size
    grid_height = 720 // snake.cell_size
    
    # Create food
    food = Food(grid_width, grid_height, snake.cell_size)
    
    print("✓ Game objects created successfully!")
except ImportError as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

# Main loop
running = True
last_time = pygame.time.get_ticks()

while running:
    current_time = pygame.time.get_ticks()
    delta_time = (current_time - last_time) / 1000.0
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
            elif event.key == pygame.K_ESCAPE:
                running = False
    
    # Update snake
    snake.update(delta_time)
    
    # Check food collision
    if snake.check_collision_with_food(food.get_position()):
        snake.grow()
        food.generate_new_position(snake.body)
    
    # Check wall collision
    snake.check_wall_collision(grid_width, grid_height)
    
    # Draw everything
    screen.fill(COLORS["BACKGROUND"])
    
    # Draw grid
    for x in range(0, 1280, snake.cell_size):
        pygame.draw.line(screen, (40, 40, 60), (x, 0), (x, 720), 1)
    for y in range(0, 720, snake.cell_size):
        pygame.draw.line(screen, (40, 40, 60), (0, y), (1280, y), 1)
    
    # Draw food
    food.draw(screen)
    
    # Draw snake
    snake.draw(screen)
    
    # Draw UI
    font = pygame.font.SysFont(None, 36)
    score_text = font.render(
        f"Score: {snake.score} | Length: {snake.get_length()} | "
        f"Food: {'SPECIAL' if food.is_special else 'NORMAL'}",
        True, (255, 255, 255)
    )
    screen.blit(score_text, (10, 10))
    
    # Draw controls
    controls = font.render(
        "Arrow Keys: Move | ESC: Exit",
        True, (200, 200, 200)
    )
    screen.blit(controls, (10, 50))
    
    # Game over check
    if not snake.is_alive:
        game_over_font = pygame.font.SysFont(None, 72)
        game_over_text = game_over_font.render("GAME OVER", True, (255, 50, 50))
        game_over_rect = game_over_text.get_rect(center=(640, 300))
        screen.blit(game_over_text, game_over_rect)
        
        restart_text = font.render("Press R to restart", True, (200, 200, 200))
        restart_rect = restart_text.get_rect(center=(640, 380))
        screen.blit(restart_text, restart_rect)
        
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                # Reset game
                snake = Snake()
                food.generate_new_position(snake.body)
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
print("Test completed!")