import pygame
import sys
from game import Game

def main():
    pygame.init()
    pygame.mixer.init()

    # --- Música de fundo ---
    pygame.mixer.music.load("assets/music/theme.mp3")
    pygame.mixer.music.set_volume(0.3)
    pygame.mixer.music.play(-1)

    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Pac-Man Clone")

    game = Game(screen)

    clock = pygame.time.Clock()
    running = True
    while running:
        dt = clock.tick(60) / 1000.0  # delta time em segundos
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        game.run()
        pygame.display.flip()

if __name__ == "__main__":
    main()
