# -*- coding: utf-8 -*-
import pygame
import os
from src.config import TILE_SIZE, IMAGES_DIR

class Entity:
    def __init__(self, x, y, image_name):
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        self.image = self._load_image(image_name)
    
    def _load_image(self, image_name):
        image_path = os.path.join(IMAGES_DIR, image_name)
        if os.path.exists(image_path):
            try:
                image = pygame.image.load(image_path).convert_alpha()
                return pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))
            except:
                pass
        return self._create_default_image()
    
    def _create_default_image(self):
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        return surface
    
    def draw(self, screen, offset_x=0, offset_y=0):
        screen.blit(self.image, (self.rect.x + offset_x, self.rect.y + offset_y))
    
    def get_position(self):
        return self.x, self.y
    
    def set_position(self, x, y):
        self.x = x
        self.y = y
        self.rect.x = x * TILE_SIZE
        self.rect.y = y * TILE_SIZE

class Player(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 'player.png')
        self.has_key = False
        self.health = 1
        self.score = 0
    
    def move_to(self, new_x, new_y):
        self.set_position(new_x, new_y)
        return True
    
    def can_move_to(self, new_x, new_y, maze):
        if 0 <= new_y < len(maze) and 0 <= new_x < len(maze[0]):
            if maze[new_y][new_x] == 1:
                return True
        return False
    
    def collect_key(self):
        self.has_key = True
    
    def use_key(self):
        if self.has_key:
            self.has_key = False
            return True
        return False
    
    def take_damage(self, damage=1):
        self.health -= damage
        return self.health <= 0

class Key(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 'key.png')
        self.collected = False

class Door(Entity):
    def __init__(self, x, y, locked=True):
        super().__init__(x, y, 'door_locked.png' if locked else 'door_open.png')
        self.locked = locked
    
    def unlock(self):
        if self.locked:
            self.locked = False
            self.image = self._load_image('door_open.png')
            return True
        return False

class Trap(Entity):
    def __init__(self, x, y, damage=1):
        super().__init__(x, y, 'trap.png')
        self.damage = damage
        self.activated = False
    
    def activate(self):
        if not self.activated:
            self.activated = True
            return self.damage
        return 0

class Exit(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 'exit.png')

class Wall(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 'wall.png')

class Floor(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 'floor.png')
