"""
EduSnake - Learn Python Through Play
Run this file to start the game.

SETUP (run once in your terminal):
    pip install pygame==2.6.1
    -- or --
    pip install -r requirements.txt

Then launch:
    python main.py
"""

import sys
import subprocess

# ── Check pygame is installed and give a clear message if not ────────────────
try:
    import pygame
except ModuleNotFoundError:
    print("=" * 60)
    print("  ERROR: pygame is not installed.")
    print()
    print("  Fix it by running this command in your terminal:")
    print()
    print("      pip install pygame==2.6.1")
    print()
    print("  Then run the game again:")
    print()
    print("      python main.py")
    print("=" * 60)
    answer = input("\nWould you like to install pygame automatically now? (y/n): ")
    if answer.strip().lower() == "y":
        print("\nInstalling pygame...")
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "pygame==2.6.1"],
            capture_output=False
        )
        if result.returncode == 0:
            print("\npygame installed successfully! Starting game...\n")
            import pygame
        else:
            print("\nInstall failed. Please run:  pip install pygame==2.6.1")
            sys.exit(1)
    else:
        sys.exit(1)

from game.screen_manager import ScreenManager
from game.audio_manager import AudioManager


def main():
    pygame.init()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("EduSnake - Learn Python Through Play")

    # Init audio AFTER pygame.init()
    AudioManager.init()

    # Apply saved settings to audio if file exists
    import json, os
    settings_file = "game_settings.json"
    if os.path.exists(settings_file):
        try:
            with open(settings_file) as f:
                AudioManager.apply_settings(json.load(f))
        except Exception:
            pass
    AudioManager.start_music()

    screen_manager = ScreenManager(screen)
    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
            screen_manager.handle_event(event)

        screen_manager.update()
        AudioManager.update_music()   # advance chiptune each frame
        screen_manager.draw(screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
