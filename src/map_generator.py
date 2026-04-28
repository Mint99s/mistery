# -*- coding: utf-8 -*-
import random
from src.config import TILE_SIZE

class MapGenerator:
    WALL = 0
    FLOOR = 1
    
    def __init__(self, width=15, height=11):
        self.width = width
        self.height = height
    
    def generate_fixed_maze(self, level=1):
        mazes = {
            1: self._create_maze_1(),
            2: self._create_maze_2(),
            3: self._create_maze_3(),
        }
        return mazes.get(level, self._create_maze_1())
    
    def _create_maze_1(self):
        maze = [
            [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
            [0,1,1,1,0,1,1,1,1,1,0,1,1,1,0],
            [0,1,0,1,0,1,0,0,0,1,0,1,0,1,0],
            [0,1,0,1,1,1,1,0,1,1,1,1,0,1,0],
            [0,1,0,0,0,0,1,0,1,0,0,0,0,1,0],
            [0,1,1,1,1,0,1,1,1,0,1,1,1,1,0],
            [0,0,0,0,1,0,0,0,0,0,1,0,0,0,0],
            [0,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
            [0,1,0,0,0,0,0,0,0,0,0,0,0,1,0],
            [0,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
            [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
        ]
        return maze
    
    def _create_maze_2(self):
        maze = [
            [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
            [0,1,1,1,1,1,0,1,0,1,1,1,1,1,0],
            [0,1,0,0,0,1,0,1,0,1,0,0,0,1,0],
            [0,1,0,1,1,1,0,1,0,1,1,1,0,1,0],
            [0,1,0,1,0,0,0,1,0,0,0,1,0,1,0],
            [0,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
            [0,0,0,0,0,0,0,1,0,0,0,0,0,0,0],
            [0,1,1,1,0,1,1,1,1,1,0,1,1,1,0],
            [0,1,0,1,0,1,0,0,0,1,0,1,0,1,0],
            [0,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
            [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
        ]
        return maze
    
    def _create_maze_3(self):
        maze = [
            [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
            [0,1,0,1,1,1,1,1,1,1,1,1,0,1,0],
            [0,1,0,1,0,0,0,1,0,0,0,1,0,1,0],
            [0,1,0,1,0,1,1,1,1,1,0,1,0,1,0],
            [0,1,0,1,0,1,0,0,0,1,0,1,0,1,0],
            [0,1,1,1,0,1,0,1,0,1,0,1,1,1,0],
            [0,0,0,1,0,1,0,1,0,1,0,1,0,0,0],
            [0,1,1,1,0,1,1,1,1,1,0,1,1,1,0],
            [0,1,0,0,0,0,0,1,0,0,0,0,0,1,0],
            [0,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
            [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
        ]
        return maze
    
    def generate_random_maze(self):
        maze = [[self.WALL for _ in range(self.width)] for _ in range(self.height)]
        
        def carve(x, y):
            maze[y][x] = self.FLOOR
            directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
            random.shuffle(directions)
            
            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                if 0 < nx < self.width - 1 and 0 < ny < self.height - 1:
                    if maze[ny][nx] == self.WALL:
                        maze[y + dy // 2][x + dx // 2] = self.FLOOR
                        carve(nx, ny)
        
        start_x = 1
        start_y = 1
        carve(start_x, start_y)
        
        maze[self.height - 2][self.width - 2] = self.FLOOR
        
        return maze
    
    def get_map_size(self):
        return self.width, self.height
