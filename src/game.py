# -*- coding: utf-8 -*-
import pygame
import os
import random
from src.config import (
    TILE_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    WHITE, BLACK, RED, GREEN, BLUE, YELLOW, GRAY, DARK_GRAY, LIGHT_GRAY, GOLD
)
from src.map_generator import MapGenerator
from src.entities import Player, Key, Door, Trap, Exit, Wall, Floor

class GameState:
    MENU = 0
    PLAYING = 1
    PAUSED = 2
    GAME_OVER = 3
    WIN = 4
    LEVEL_COMPLETE = 5

def _get_chinese_font(size):
    font_names = ["simhei", "msyh", "microsoftyahei", "simsun", "nsimsun", "fangsong", "kaiti", "arial"]
    for name in font_names:
        try:
            font = pygame.font.SysFont(name, size)
            test_surface = font.render("测试", True, WHITE)
            if test_surface.get_width() > 0:
                return font
        except:
            continue
    return pygame.font.Font(None, size)

class Game:
    def __init__(self):
        pygame.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("迷宫逃脱 - Maze Escape")
        
        self.clock = pygame.time.Clock()
        
        self.font_large = _get_chinese_font(64)
        self.font_medium = _get_chinese_font(48)
        self.font_small = _get_chinese_font(32)
        
        self.state = GameState.MENU
        self.level = 1
        self.max_level = 3
        self.score = 0
        
        self.player = None
        self.keys = []
        self.doors = []
        self.traps = []
        self.exit = None
        self.walls = []
        self.floors = []
        self.maze = None
        
        self.time_limit = 60
        self.time_remaining = self.time_limit
        self.last_time = pygame.time.get_ticks()
        
        self.offset_x = 0
        self.offset_y = 0
        
        self.map_generator = MapGenerator()
        self._load_background()
    
    def _load_background(self):
        bg_path = os.path.join('assets', 'images', 'background.png')
        if os.path.exists(bg_path):
            try:
                self.background = pygame.image.load(bg_path).convert()
                self.background = pygame.transform.scale(self.background, (SCREEN_WIDTH, SCREEN_HEIGHT))
            except:
                self.background = None
        else:
            self.background = None
    
    def _calculate_offset(self):
        map_width = len(self.maze[0]) * TILE_SIZE
        map_height = len(self.maze) * TILE_SIZE
        
        player_screen_x = self.player.rect.x
        player_screen_y = self.player.rect.y
        
        target_offset_x = SCREEN_WIDTH // 2 - player_screen_x - TILE_SIZE // 2
        target_offset_y = SCREEN_HEIGHT // 2 - player_screen_y - TILE_SIZE // 2
        
        min_offset_x = SCREEN_WIDTH - map_width
        max_offset_x = 0
        min_offset_y = SCREEN_HEIGHT - map_height
        max_offset_y = 0
        
        self.offset_x = max(min(target_offset_x, max_offset_x), min_offset_x)
        self.offset_y = max(min(target_offset_y, max_offset_y), min_offset_y)
    
    def generate_level(self, level):
        self.maze = self.map_generator.generate_fixed_maze(level)
        
        self.walls = []
        self.floors = []
        self.keys = []
        self.doors = []
        self.traps = []
        
        for y, row in enumerate(self.maze):
            for x, tile in enumerate(row):
                if tile == 0:
                    self.walls.append(Wall(x, y))
                else:
                    self.floors.append(Floor(x, y))
        
        self.player = Player(1, 1)
        
        key_positions = self._find_suitable_positions(['key'], level)
        for pos in key_positions:
            self.keys.append(Key(pos[0], pos[1]))
            self.maze[pos[1]][pos[0]] = 1
        
        door_positions = self._find_suitable_positions(['door'], level)
        for pos in door_positions:
            self.doors.append(Door(pos[0], pos[1], locked=True))
        
        trap_count = min(level + 1, 5)
        trap_positions = self._find_suitable_positions(['trap'] * trap_count, level)
        for pos in trap_positions:
            self.traps.append(Trap(pos[0], pos[1]))
        
        exit_x = len(self.maze[0]) - 2
        exit_y = len(self.maze) - 2
        self.exit = Exit(exit_x, exit_y)
        
        self.time_limit = max(30, 90 - (level - 1) * 15)
        self.time_remaining = self.time_limit
        self.last_time = pygame.time.get_ticks()
    
    def _find_suitable_positions(self, items, level):
        positions = []
        used_positions = set()
        used_positions.add((1, 1))
        used_positions.add((len(self.maze[0]) - 2, len(self.maze) - 2))
        
        floor_positions = []
        for y, row in enumerate(self.maze):
            for x, tile in enumerate(row):
                if tile == 1 and (x, y) not in used_positions:
                    floor_positions.append((x, y))
        
        random.shuffle(floor_positions)
        
        for i, item in enumerate(items):
            if i < len(floor_positions):
                positions.append(floor_positions[i])
                used_positions.add(floor_positions[i])
        
        return positions
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self.start_game()
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                    else:
                        self.handle_movement(event.key)
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_SPACE:
                        self.state = GameState.PLAYING
                elif self.state in [GameState.GAME_OVER, GameState.WIN]:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self.state = GameState.MENU
                elif self.state == GameState.LEVEL_COMPLETE:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self.next_level()
        
        return True
    
    def handle_movement(self, key):
        dx, dy = 0, 0
        
        if key == pygame.K_UP or key == pygame.K_w:
            dy = -1
        elif key == pygame.K_DOWN or key == pygame.K_s:
            dy = 1
        elif key == pygame.K_LEFT or key == pygame.K_a:
            dx = -1
        elif key == pygame.K_RIGHT or key == pygame.K_d:
            dx = 1
        
        if dx != 0 or dy != 0:
            new_x = self.player.x + dx
            new_y = self.player.y + dy
            
            for door in self.doors:
                if door.x == new_x and door.y == new_y:
                    if door.locked:
                        if self.player.use_key():
                            door.unlock()
                            self.player.move(dx, dy, self.maze)
                        return
                    else:
                        self.player.move(dx, dy, self.maze)
                        return
            
            self.player.move(dx, dy, self.maze)
    
    def check_collisions(self):
        player_pos = (self.player.x, self.player.y)
        
        for key in self.keys[:]:
            if (key.x, key.y) == player_pos and not key.collected:
                key.collected = True
                self.keys.remove(key)
                self.player.collect_key()
                self.score += 10
        
        for trap in self.traps:
            if (trap.x, trap.y) == player_pos and not trap.activated:
                damage = trap.activate()
                if self.player.take_damage(damage):
                    self.state = GameState.GAME_OVER
        
        if (self.exit.x, self.exit.y) == player_pos:
            keys_needed = len(self.doors)
            if keys_needed == 0 or all(not door.locked for door in self.doors):
                self.level_complete()
    
    def level_complete(self):
        self.score += int(self.time_remaining * 10)
        if self.level >= self.max_level:
            self.state = GameState.WIN
        else:
            self.state = GameState.LEVEL_COMPLETE
    
    def next_level(self):
        self.level += 1
        self.generate_level(self.level)
        self.state = GameState.PLAYING
    
    def start_game(self):
        self.level = 1
        self.score = 0
        self.generate_level(self.level)
        self.state = GameState.PLAYING
    
    def update(self):
        if self.state == GameState.PLAYING:
            current_time = pygame.time.get_ticks()
            if current_time - self.last_time >= 1000:
                self.time_remaining -= 1
                self.last_time = current_time
                
                if self.time_remaining <= 0:
                    self.state = GameState.GAME_OVER
            
            self.check_collisions()
            self._calculate_offset()
    
    def draw(self):
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill(DARK_GRAY)
        
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.PLAYING:
            self.draw_game()
            self.draw_ui()
        elif self.state == GameState.PAUSED:
            self.draw_game()
            self.draw_paused()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
        elif self.state == GameState.WIN:
            self.draw_win()
        elif self.state == GameState.LEVEL_COMPLETE:
            self.draw_level_complete()
        
        pygame.display.flip()
    
    def draw_menu(self):
        title = self.font_large.render("迷宫逃脱", True, GOLD)
        subtitle = self.font_medium.render("Maze Escape", True, YELLOW)
        start_text = self.font_small.render("按 空格键 或 回车键 开始游戏", True, WHITE)
        controls_text1 = self.font_small.render("方向键/WASD: 移动", True, LIGHT_GRAY)
        controls_text2 = self.font_small.render("收集钥匙打开门，避开陷阱，到达出口！", True, LIGHT_GRAY)
        
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 100))
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 180))
        self.screen.blit(start_text, (SCREEN_WIDTH // 2 - start_text.get_width() // 2, 280))
        self.screen.blit(controls_text1, (SCREEN_WIDTH // 2 - controls_text1.get_width() // 2, 350))
        self.screen.blit(controls_text2, (SCREEN_WIDTH // 2 - controls_text2.get_width() // 2, 400))
    
    def draw_game(self):
        for floor in self.floors:
            floor.draw(self.screen, self.offset_x, self.offset_y)
        
        for wall in self.walls:
            wall.draw(self.screen, self.offset_x, self.offset_y)
        
        for trap in self.traps:
            trap.draw(self.screen, self.offset_x, self.offset_y)
        
        for key in self.keys:
            key.draw(self.screen, self.offset_x, self.offset_y)
        
        for door in self.doors:
            door.draw(self.screen, self.offset_x, self.offset_y)
        
        self.exit.draw(self.screen, self.offset_x, self.offset_y)
        self.player.draw(self.screen, self.offset_x, self.offset_y)
    
    def draw_ui(self):
        ui_bg = pygame.Surface((SCREEN_WIDTH, 50))
        ui_bg.set_alpha(200)
        ui_bg.fill(DARK_GRAY)
        self.screen.blit(ui_bg, (0, 0))
        
        level_text = self.font_small.render(f"关卡: {self.level}/{self.max_level}", True, WHITE)
        self.screen.blit(level_text, (20, 10))
        
        score_text = self.font_small.render(f"分数: {self.score}", True, GOLD)
        self.screen.blit(score_text, (200, 10))
        
        time_color = GREEN if self.time_remaining > 10 else RED
        time_text = self.font_small.render(f"时间: {self.time_remaining}s", True, time_color)
        self.screen.blit(time_text, (400, 10))
        
        key_status = "已获得钥匙" if self.player.has_key else "无钥匙"
        key_color = YELLOW if self.player.has_key else GRAY
        key_text = self.font_small.render(key_status, True, key_color)
        self.screen.blit(key_text, (600, 10))
        
        pause_text = self.font_small.render("ESC: 暂停", True, LIGHT_GRAY)
        self.screen.blit(pause_text, (SCREEN_WIDTH - pause_text.get_width() - 20, 10))
    
    def draw_paused(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        pause_title = self.font_large.render("游戏暂停", True, WHITE)
        resume_text = self.font_medium.render("按 ESC 或 空格键 继续", True, LIGHT_GRAY)
        
        self.screen.blit(pause_title, (SCREEN_WIDTH // 2 - pause_title.get_width() // 2, 200))
        self.screen.blit(resume_text, (SCREEN_WIDTH // 2 - resume_text.get_width() // 2, 300))
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_title = self.font_large.render("游戏失败", True, RED)
        score_text = self.font_medium.render(f"最终分数: {self.score}", True, WHITE)
        level_text = self.font_medium.render(f"到达关卡: {self.level}", True, LIGHT_GRAY)
        restart_text = self.font_small.render("按 空格键 或 回车键 返回主菜单", True, GRAY)
        
        self.screen.blit(game_over_title, (SCREEN_WIDTH // 2 - game_over_title.get_width() // 2, 150))
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 250))
        self.screen.blit(level_text, (SCREEN_WIDTH // 2 - level_text.get_width() // 2, 310))
        self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 400))
    
    def draw_win(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        win_title = self.font_large.render("恭喜通关！", True, GOLD)
        score_text = self.font_medium.render(f"最终分数: {self.score}", True, WHITE)
        menu_text = self.font_small.render("按 空格键 或 回车键 返回主菜单", True, GRAY)
        
        self.screen.blit(win_title, (SCREEN_WIDTH // 2 - win_title.get_width() // 2, 180))
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 280))
        self.screen.blit(menu_text, (SCREEN_WIDTH // 2 - menu_text.get_width() // 2, 380))
    
    def draw_level_complete(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        level_complete_title = self.font_large.render("关卡完成！", True, GREEN)
        next_level_text = self.font_medium.render(f"即将进入第 {self.level + 1} 关", True, WHITE)
        continue_text = self.font_small.render("按 空格键 或 回车键 继续", True, LIGHT_GRAY)
        
        self.screen.blit(level_complete_title, (SCREEN_WIDTH // 2 - level_complete_title.get_width() // 2, 180))
        self.screen.blit(next_level_text, (SCREEN_WIDTH // 2 - next_level_text.get_width() // 2, 280))
        self.screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, 380))
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
