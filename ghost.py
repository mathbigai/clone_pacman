import pygame, random, collections, os
import settings as S
from tilemap import TileMap

class Ghost:
    def __init__(self, tilemap: TileMap, name="red", spawn_index=0):
        # spawn específico (cada fantasma pode receber spawn_index diferente)
        spawns = tilemap.ghost_starts()
        if spawns and spawn_index < len(spawns):
            sx, sy = spawns[spawn_index]
        else:
            sx, sy = tilemap.player_start()

        self.spawn_tile = (sx, sy)  # <<< salva o spawn correto
        self.x = sx * S.TILE_SIZE + S.TILE_SIZE/2
        self.y = sy * S.TILE_SIZE + S.TILE_SIZE/2
        self.dir = pygame.Vector2(1, 0)
        self.tilemap = tilemap
        self.radius = S.TILE_SIZE * 0.35
        self.frightened = 0.0
        self.name = name

        # fator de escala para deixar menor
        self.scale_factor = 0.8
        ghost_size = int(S.TILE_SIZE * self.scale_factor)

        # --- sprites ---
        BASE = os.path.join("assets", "sprites", "ghost", name)
        self.animations = {
            "right": [pygame.image.load(os.path.join(BASE, "right_1.png")),
                      pygame.image.load(os.path.join(BASE, "right_2.png"))],
            "left":  [pygame.image.load(os.path.join(BASE, "left_1.png")),
                      pygame.image.load(os.path.join(BASE, "left_2.png"))],
            "up":    [pygame.image.load(os.path.join(BASE, "top_1.png")),
                      pygame.image.load(os.path.join(BASE, "top_2.png"))],
            "down":  [pygame.image.load(os.path.join(BASE, "down_1.png")),
                      pygame.image.load(os.path.join(BASE, "down_2.png"))],
        }

        # sprites vulneráveis
        BASE_F = os.path.join("assets", "sprites", "ghost")
        self.frightened_sprites = [
            pygame.image.load(os.path.join(BASE_F, "ghost_1.png")),
            pygame.image.load(os.path.join(BASE_F, "ghost_2.png")),
        ]

        # redimensionar
        for k in self.animations:
            self.animations[k] = [pygame.transform.scale(img, (ghost_size, ghost_size)) for img in self.animations[k]]
        self.frightened_sprites = [pygame.transform.scale(img, (ghost_size, ghost_size)) for img in self.frightened_sprites]

        self.anim_timer = 0.0
        self.anim_index = 0

    def tile_pos(self):
        return int(self.x // S.TILE_SIZE), int(self.y // S.TILE_SIZE)

    def center_in_tile(self):
        cx = (int(self.x // S.TILE_SIZE) + 0.5) * S.TILE_SIZE
        cy = (int(self.y // S.TILE_SIZE) + 0.5) * S.TILE_SIZE
        return pygame.Vector2(cx, cy)

    def set_frightened(self, seconds: float):
        self.frightened = seconds

    def respawn(self):
        """Volta para o spawn original"""
        sx, sy = self.spawn_tile
        self.x = sx * S.TILE_SIZE + S.TILE_SIZE/2
        self.y = sy * S.TILE_SIZE + S.TILE_SIZE/2
        self.dir = pygame.Vector2(1, 0)
        self.frightened = 0

    def _neighbors(self, tx, ty):
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny = tx+dx, ty+dy
            if 0<=nx<self.tilemap.w and 0<=ny<self.tilemap.h and not self.tilemap.is_wall(nx,ny):
                yield (nx,ny)

    def _bfs_next_step(self, start, goal):
        if start == goal: return start
        q = collections.deque([start])
        came = {start: None}
        while q:
            v = q.popleft()
            if v == goal:
                break
            for nb in self._neighbors(*v):
                if nb not in came:
                    came[nb] = v
                    q.append(nb)
        if goal not in came:
            return None
        # reconstruct path
        cur = goal
        path = [cur]
        while came[cur] is not None:
            cur = came[cur]
            path.append(cur)
        path.reverse()
        return path[1] if len(path)>1 else goal

    def update(self, dt: float, player_tile, occupied_tiles):
        speed = (S.FRIGHTENED_SPEED if self.frightened>0 else S.GHOST_SPEED) * S.TILE_SIZE
        if self.frightened>0:
            self.frightened -= dt

        # animação
        self.anim_timer += dt
        if self.anim_timer > 0.2:
            self.anim_timer = 0.0
            self.anim_index = (self.anim_index + 1) % 2

        # se estiver no centro do tile, decide
        center = self.center_in_tile()
        if (pygame.Vector2(self.x, self.y) - center).length() < 2.0:
            self.x, self.y = center.x, center.y
            tx, ty = self.tile_pos()

            next_tile = None
            if self.frightened>0:
                choices = [(1,0),(-1,0),(0,1),(0,-1)]
                random.shuffle(choices)
                for dx, dy in choices:
                    nx, ny = tx+dx, ty+dy
                    if not self.tilemap.is_wall(nx, ny) and (dx,dy)!=(-int(self.dir.x), -int(self.dir.y)):
                        if (nx, ny) not in occupied_tiles:  # <<< evita sobreposição
                            self.dir = pygame.Vector2(dx,dy)
                            next_tile = (nx, ny)
                            break
            else:
                nxt = self._bfs_next_step((tx,ty), player_tile)
                if nxt is not None and nxt not in occupied_tiles:  # <<< evita sobreposição
                    dx = nxt[0]-tx; dy = nxt[1]-ty
                    self.dir = pygame.Vector2(dx,dy)
                    next_tile = nxt

            if next_tile:
                occupied_tiles.add(next_tile)

        self.x += self.dir.x * speed * dt
        self.y += self.dir.y * speed * dt

    def draw(self, surf: pygame.Surface):
        if self.frightened>0:
            img = self.frightened_sprites[self.anim_index]
        else:
            if self.dir.x > 0:   anim = "right"
            elif self.dir.x < 0: anim = "left"
            elif self.dir.y < 0: anim = "up"
            else:                anim = "down"
            img = self.animations[anim][self.anim_index]

        rect = img.get_rect(center=(int(self.x), int(self.y)))
        surf.blit(img, rect)
