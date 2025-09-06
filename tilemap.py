from typing import List, Tuple, Optional
from settings import TILE_SIZE
import pygame, os

WALL = '#'; PELLET = '.'; POWER = 'o'; PLAYER = 'P'; GHOST = 'G'; EMPTY = ' '

class TileMap:
    def __init__(self, lines: List[str]):
        self.lines = [line.rstrip('\n') for line in lines]
        self.h = len(self.lines)
        self.w = max(len(l) for l in self.lines) if self.h else 0
        # pad lines para mesma largura
        self.lines = [l.ljust(self.w) for l in self.lines]
        self.grid = [[c for c in l] for l in self.lines]
        self._player_start = None
        self._ghost_starts = []
        self._pellet_count = 0
        self._parse()

        # --- carregar sprites ---
        base_item = os.path.join("assets", "sprites", "item")
        # Power Pellet (item que deixa fantasmas assustados)
        power_path = os.path.join(base_item, "item_1.png")
        self.power_image = pygame.image.load(power_path).convert_alpha()
        self.power_image = pygame.transform.scale(self.power_image, (TILE_SIZE, TILE_SIZE))
        # reduzir o tamanho para caber melhor (60% do tile)
        self.power_image = self.scale_item(self.power_image, 0.6)

    @classmethod
    def from_file(cls, path: str):
        with open(path, 'r', encoding='utf-8') as f:
            return cls(f.readlines())

    def _parse(self):
        for y,row in enumerate(self.grid):
            for x,c in enumerate(row):
                if c == PLAYER:
                    self._player_start = (x,y)
                    self.grid[y][x] = EMPTY
                elif c == GHOST:
                    self._ghost_starts.append((x,y))
                    self.grid[y][x] = EMPTY
                elif c == PELLET:
                    self._pellet_count += 1
                elif c == POWER:
                    self._pellet_count += 1

    @property
    def pixel_size(self) -> Tuple[int,int]:
        return (self.w * TILE_SIZE, self.h * TILE_SIZE)

    def is_wall(self, tx:int, ty:int) -> bool:
        if 0 <= tx < self.w and 0 <= ty < self.h:
            return self.grid[ty][tx] == WALL
        return True

    def has_pellet(self, tx:int, ty:int) -> bool:
        if 0 <= tx < self.w and 0 <= ty < self.h:
            return self.grid[ty][tx] in (PELLET, POWER)
        return False

    def take_pellet(self, tx:int, ty:int) -> Optional[str]:
        if 0 <= tx < self.w and 0 <= ty < self.h:
            c = self.grid[ty][tx]
            if c in (PELLET, POWER):
                self.grid[ty][tx] = EMPTY
                self._pellet_count -= 1
                return c
        return None

    def remaining_pellets(self) -> int:
        return self._pellet_count

    def player_start(self) -> Tuple[int,int]:
        return self._player_start

    def ghost_starts(self) -> List[Tuple[int,int]]:
        return list(self._ghost_starts)

    def neighbors(self, tx:int, ty:int):
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny = tx+dx, ty+dy
            if 0<=nx<self.w and 0<=ny<self.h and not self.is_wall(nx,ny):
                yield (nx,ny)

    def scale_item(self, image: pygame.Surface, scale: float) -> pygame.Surface:
        """
        Reduz (ou aumenta) o tamanho da sprite do item mantendo a proporção.
        :param image: Surface original.
        :param scale: Fator de escala (ex: 0.6 = 60% do tamanho original).
        :return: Nova surface redimensionada.
        """
        w, h = image.get_size()
        new_w, new_h = int(w * scale), int(h * scale)
        return pygame.transform.smoothscale(image, (new_w, new_h))

    def draw(self, surface: pygame.Surface):
        import settings as S
        for y,row in enumerate(self.grid):
            for x,c in enumerate(row):
                px,py = x*S.TILE_SIZE, y*S.TILE_SIZE
                if c == WALL:
                    pygame.draw.rect(surface, S.WALL, (px,py,S.TILE_SIZE,S.TILE_SIZE))
                elif c == PELLET:
                    pygame.draw.circle(surface, S.PELLET, (px+S.TILE_SIZE//2, py+S.TILE_SIZE//2), 3)
                elif c == POWER:
                    rect = self.power_image.get_rect(center=(px+S.TILE_SIZE//2, py+S.TILE_SIZE//2))
                    surface.blit(self.power_image, rect)
