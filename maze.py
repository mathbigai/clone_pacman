import pygame
import settings as S
from tilemap import TileMap, PELLET, POWER

class Maze:
    def __init__(self, tilemap: TileMap):
        self.map = tilemap

    def draw(self, surf: pygame.Surface):
        self.map.draw(surf)

    def try_eat(self, tx:int, ty:int):
        return self.map.take_pellet(tx, ty)

    def pellets_left(self) -> int:
        return self.map.remaining_pellets()
