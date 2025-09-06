from pathlib import Path

# Tamanho e FPS
TILE_SIZE = 24
WIDTH = 28 * TILE_SIZE
HEIGHT = 31 * TILE_SIZE
FPS = 60

# Velocidades (tiles por segundo convertidos para px/s no código)
PLAYER_SPEED = 6.0
GHOST_SPEED = 5.0
FRIGHTENED_SPEED = 3.5

# Cores (R,G,B)
BLACK  = (0, 0, 0)
WHITE  = (255, 255, 255)
YELLOW = (255, 207, 64)
BLUE   = (60, 110, 200)
PINK   = (255, 130, 200)
ORANGE = (255, 170, 50)
RED    = (220, 60, 60)
WALL   = (33, 33, 66)
PELLET = (250, 250, 210)
POWER  = (180, 220, 255)

# Pontuação
PELLET_SCORE = 10
POWER_SCORE = 50
GHOST_SCORE = 200

# Timings
FRIGHTENED_TIME = 6.0  # segundos

LEVELS_DIR = Path(__file__).parent / "levels"
ASSETS_DIR = Path(__file__).parent / "assets"
FONT_NAME = None  # usa fonte padrão do sistema; coloque um .ttf em assets/fonts e aponte aqui se preferir.
