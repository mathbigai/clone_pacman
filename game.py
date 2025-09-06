import pygame, glob, os
from pathlib import Path
import settings as S
from tilemap import TileMap, PELLET, POWER
from maze import Maze
from player import Player
from ghost import Ghost

class Game:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.level_paths = sorted(glob.glob(str(S.LEVELS_DIR / "*.txt")))
        self.font = pygame.font.Font(S.ASSETS_DIR / "fonts" / "OpenSans-Regular.ttf" if S.FONT_NAME else None, 20)
        self.reset_to_menu()

        BASE = Path(__file__).parent
        self.menu_music = str(BASE / "assets" / "music" / "menu.mp3")
        self.game_music = str(BASE / "assets" / "music" / "theme.mp3")
        self.playing_music = None

        # Sons de efeitos
        try:
            self.hit_sound = pygame.mixer.Sound(BASE / "assets/sounds/hit.wav")
        except Exception as e:
            self.hit_sound = None
            print("Aviso: não foi possível carregar hit.wav", e)

        try:
            self.eat_sound = pygame.mixer.Sound(BASE / "assets/sounds/eat_ghost.wav")
        except Exception as e:
            self.eat_sound = None
            print("Aviso: não foi possível carregar eat_ghost.wav", e)

        try:
            self.death_sound = pygame.mixer.Sound(BASE / "assets/sounds/death.wav")
        except Exception as e:
            self.death_sound = None
            print("Aviso: não foi possível carregar death.wav", e)

        self.state = "menu"
        self.current_level = None

    def reset_to_menu(self):
        self.state = "menu"
        self.selected = 0
        self.current_level = None

    def load_level(self, level_path):
        tilemap = TileMap.from_file(level_path)
        self.maze = Maze(tilemap)
        self.player = Player(tilemap)
        gstarts = tilemap.ghost_starts() or [tilemap.player_start()]
        colors = ["red", "pink", "blue", "orange"]
        self.ghosts = [Ghost(tilemap, name=colors[i % len(colors)]) for i, _ in enumerate(gstarts)]
        for g, (gx, gy) in zip(self.ghosts, gstarts):
            g.x = gx * S.TILE_SIZE + S.TILE_SIZE / 2
            g.y = gy * S.TILE_SIZE + S.TILE_SIZE / 2
        self.state = "playing"
        self.current_level = level_path

    def handle_menu(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_DOWN, pygame.K_s):
                    self.selected = (self.selected + 1) % len(self.level_paths)
                if e.key in (pygame.K_UP, pygame.K_w):
                    self.selected = (self.selected - 1) % len(self.level_paths)
                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.load_level(self.level_paths[self.selected])

    def update_playing(self, dt, events):
        keys = pygame.key.get_pressed()
        self.player.set_input(keys)

        if keys[pygame.K_ESCAPE]:
            self.reset_to_menu()
            return
        if keys[pygame.K_r]:
            self.load_level(self.current_level)
            return

        self.player.update(dt)
        ptile = self.player.tile_pos()

        # Come pellets
        ate = self.maze.try_eat(*ptile)
        if ate == PELLET:
            self.player.score += S.PELLET_SCORE
        elif ate == POWER:
            self.player.score += S.POWER_SCORE
            for g in self.ghosts:
                g.set_frightened(S.FRIGHTENED_TIME)

        # Ghosts
        # controle de ocupação para os fantasmas
        occupied_tiles = set()

        for g in self.ghosts:
            g.update(dt, ptile, occupied_tiles)
            if pygame.Vector2(g.x, g.y).distance_to((self.player.x, self.player.y)) < (g.radius + self.player.radius) * 0.9:
                if g.frightened > 0:
                    self.player.score += S.GHOST_SCORE
                    sx, sy = self.maze.map.ghost_starts()[0] if self.maze.map.ghost_starts() else self.maze.map.player_start()
                    g.x = sx * S.TILE_SIZE + S.TILE_SIZE / 2
                    g.y = sy * S.TILE_SIZE + S.TILE_SIZE / 2
                    g.frightened = 0.0
                else:
                    self.player.lives -= 1
                    if self.player.lives <= 0:
                        if self.death_sound:
                            self.death_sound.play()
                        # --- toca animação de morte ---
                        self.player.die()
                        self.state = "gameover"
                    else:
                        # reset player & ghosts
                        if self.hit_sound:
                            self.hit_sound.play()
                        sx, sy = self.maze.map.player_start()
                        self.player.x = sx * S.TILE_SIZE + S.TILE_SIZE / 2
                        self.player.y = sy * S.TILE_SIZE + S.TILE_SIZE / 2
                        for i, g in enumerate(self.ghosts):
                            gs = self.maze.map.ghost_starts()
                            if gs:
                                gx, gy = gs[i % len(gs)]
                            else:
                                gx, gy = self.maze.map.player_start()
                            g.x = gx * S.TILE_SIZE + S.TILE_SIZE / 2
                            g.y = gy * S.TILE_SIZE + S.TILE_SIZE / 2

        # Win
        if self.maze.pellets_left() == 0:
            self.state = "win"

    def draw_hud(self):
        score = self.font.render(f"Score: {self.player.score}", True, S.WHITE)
        lives = self.font.render(f"Lives: {self.player.lives}", True, S.WHITE)
        self.screen.blit(score, (8, 4))
        self.screen.blit(lives, (200, 4))

    def remove_txt_extension(self, filename):
    #Remove a extensão .txt de um nome de arquivo, se existir.
        if filename.lower().endswith(".txt"):
            return filename[:-4]  # Remove os últimos 4 caracteres (.txt)
        return filename

    def draw_menu(self):
        self.screen.fill(S.BLACK)
        title = self.font.render("Pac-Clone — Escolha a fase", True, S.YELLOW)
        self.screen.blit(title, (20, 20))

        for i, path in enumerate(self.level_paths):
            name = os.path.basename(path)
            name = self.remove_txt_extension(name)  # Remove o .txt
            color = S.WHITE if i != self.selected else S.YELLOW
            surf = self.font.render(f"{i + 1}. {name}", True, color)
            self.screen.blit(surf, (40, 70 + i * 30))

    def draw_playing(self):
        self.screen.fill(S.BLACK)
        self.maze.draw(self.screen)
        for g in self.ghosts:
            g.draw(self.screen)
        self.player.draw(self.screen)
        self.draw_hud()

    def draw_text_center(self, text, color):
        surf = self.font.render(text, True, color)
        rect = surf.get_rect(center=(self.screen.get_width() / 2, self.screen.get_height() / 2))
        self.screen.blit(surf, rect)

    def play_music(self, music_path):
        if self.playing_music != music_path:
            pygame.mixer.music.stop()
            try:
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.play(-1)
                self.playing_music = music_path
            except Exception as e:
                print("Não foi possível tocar música:", e)

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(S.FPS) / 1000.0
            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT:
                    running = False

            # Troca de música conforme o estado
            if self.state == "menu":
                self.play_music(self.menu_music)
                self.handle_menu(events)
                self.draw_menu()
            elif self.state == "playing":
                self.play_music(self.game_music)
                self.update_playing(dt, events)
                self.draw_playing()
            elif self.state == "win":
                self.play_music(self.game_music)
                self.draw_playing()
                self.draw_text_center("Fase completa! Pressione ESC para menu.", S.PINK)
                keys = pygame.key.get_pressed()
                if keys[pygame.K_ESCAPE]:
                    self.reset_to_menu()
            elif self.state == "gameover":
                self.play_music(self.game_music)
                self.player.update(dt)   # <--- ainda anima o player!
                self.draw_playing()
                if not self.player.dying:  # só mostra o texto quando acabar a animação
                    self.draw_text_center("Game Over — ESC volta ao menu", S.RED)
                    self.player.update(0)
                    keys = pygame.key.get_pressed()
                    if keys[pygame.K_ESCAPE]:
                        self.reset_to_menu()

            pygame.display.flip()
