import pygame, os
import settings as S
from tilemap import TileMap

def clamp(v, a, b): 
    return max(a, min(b, v))

class Player(pygame.sprite.Sprite):
    def __init__(self, tilemap: TileMap):
        super().__init__()
        sx, sy = tilemap.player_start()
        self.x = sx * S.TILE_SIZE + S.TILE_SIZE / 2
        self.y = sy * S.TILE_SIZE + S.TILE_SIZE / 2
        self.dir = pygame.Vector2(0, 0)
        self.next_dir = pygame.Vector2(0, 0)
        self.tilemap = tilemap
        self.radius = S.TILE_SIZE * 0.5
        self.lives = 3
        self.alive = True
        self.dying = False
        self.score = 0

        # --- Animações ---
        base_path = os.path.join("assets", "sprites", "pacman")
        self.animations = {
            "right": [pygame.image.load(os.path.join(base_path, f"right_{i}.png")) for i in range(1, 3)],
            "left":  [pygame.image.load(os.path.join(base_path, f"left_{i}.png")) for i in range(1, 3)],
            "up":    [pygame.image.load(os.path.join(base_path, f"up_{i}.png")) for i in range(1, 3)],
            "down":  [pygame.image.load(os.path.join(base_path, f"down_{i}.png")) for i in range(1, 3)],
            "death": [pygame.image.load(os.path.join(base_path, f"death_{i}.png")) for i in range(1, 14)],
        }

        self.direction_name = "right"
        self.frame = 0
        self.animation_timer = 0
        self.animation_speed = 0.1  # segundos por frame
        self.image = self.animations[self.direction_name][self.frame]
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def tile_pos(self):
        return int(self.x // S.TILE_SIZE), int(self.y // S.TILE_SIZE)

    def center_in_tile(self):
        cx = (int(self.x // S.TILE_SIZE) + 0.5) * S.TILE_SIZE
        cy = (int(self.y // S.TILE_SIZE) + 0.5) * S.TILE_SIZE
        return pygame.Vector2(cx, cy)

    def set_input(self, keys):
        if self.dying:  # não controla mais quando está morrendo
            return
        d = pygame.Vector2(0, 0)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: 
            d = pygame.Vector2(-1, 0)
            self.direction_name = "left"
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: 
            d = pygame.Vector2(1, 0)
            self.direction_name = "right"
        if keys[pygame.K_UP] or keys[pygame.K_w]: 
            d = pygame.Vector2(0, -1)
            self.direction_name = "up"
        if keys[pygame.K_DOWN] or keys[pygame.K_s]: 
            d = pygame.Vector2(0, 1)
            self.direction_name = "down"
        if d.length_squared() > 0:
            self.next_dir = d

    def can_move(self, d: pygame.Vector2) -> bool:
        tx, ty = self.tile_pos()
        nx, ny = tx + int(d.x), ty + int(d.y)
        return not self.tilemap.is_wall(nx, ny)

    def update(self, dt: float):
        if self.dying:
            # --- Animação de morte ---
            self.animation_timer += dt
            if self.animation_timer >= self.animation_speed:
                self.animation_timer = 0
                self.frame += 1
                if self.frame < len(self.animations["death"]):
                    self.image = self.animations["death"][self.frame]
                    self.rect = self.image.get_rect(center=(self.x, self.y))
                else:
                    # terminou a animação
                    self.alive = False
                    self.dying = False
                    # deixa invisível (superfície transparente 1x1)
                    self.image = pygame.Surface((1, 1), pygame.SRCALPHA)
            return

        # --- Movimento normal ---
        speed = S.PLAYER_SPEED * S.TILE_SIZE

        if self.next_dir.length_squared() > 0:
            center = self.center_in_tile()
            if (pygame.Vector2(self.x, self.y) - center).length() < 2.0 and self.can_move(self.next_dir):
                self.dir = self.next_dir
                self.x, self.y = center.x, center.y

        if self.can_move(self.dir):
            self.x += self.dir.x * speed * dt
            self.y += self.dir.y * speed * dt
        else:
            c = self.center_in_tile()
            self.x, self.y = c.x, c.y

        # --- Atualizar animação normal ---
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            frames = self.animations[self.direction_name]
            self.frame = (self.frame + 1) % len(frames)
            self.image = frames[self.frame]

        self.rect = self.image.get_rect(center=(self.x, self.y))

    def die(self):
        """Inicia a animação de morte"""
        self.dying = True
        self.frame = 0
        self.animation_timer = 0
        self.dir = pygame.Vector2(0, 0)
        self.image = self.animations["death"][0]  # garante início correto
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def draw(self, surf: pygame.Surface):
        surf.blit(self.image, self.rect)
