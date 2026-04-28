# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont

try:
    from src.config import TILE_SIZE, IMAGES_DIR
except ImportError:
    TILE_SIZE = 48
    IMAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'images')

def create_brick_texture():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (101, 67, 33, 255))
    draw = ImageDraw.Draw(img)
    
    brick_color = (139, 69, 19, 255)
    mortar_color = (194, 178, 128, 255)
    
    for row in range(4):
        offset = (row % 2) * (TILE_SIZE // 4)
        for col in range(5):
            x = col * (TILE_SIZE // 4) - offset + (TILE_SIZE // 8)
            y = row * (TILE_SIZE // 4)
            if x < 0:
                x = 0
            draw.rectangle([x + 1, y + 1, x + TILE_SIZE // 4 - 2, y + TILE_SIZE // 4 - 2], 
                         fill=brick_color, outline=mortar_color, width=1)
    
    return img

def create_floor_texture():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (200, 180, 160, 255))
    draw = ImageDraw.Draw(img)
    
    for i in range(0, TILE_SIZE, 8):
        if i % 16 == 0:
            draw.rectangle([0, i, TILE_SIZE, i + 4], fill=(190, 170, 150, 255))
    
    return img

def create_player():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = TILE_SIZE // 2
    radius = TILE_SIZE // 2 - 4
    
    draw.ellipse([center - radius, center - radius, center + radius, center + radius],
                 fill=(0, 191, 255, 255), outline=(0, 100, 150, 255), width=3)
    
    eye_offset = radius // 3
    draw.ellipse([center - eye_offset - 3, center - eye_offset - 3, 
                  center - eye_offset + 3, center - eye_offset + 3], fill=(255, 255, 255, 255))
    draw.ellipse([center + eye_offset - 3, center - eye_offset - 3, 
                  center + eye_offset + 3, center - eye_offset + 3], fill=(255, 255, 255, 255))
    
    draw.ellipse([center - eye_offset - 1, center - eye_offset - 1, 
                  center - eye_offset + 1, center - eye_offset + 1], fill=(0, 0, 0, 255))
    draw.ellipse([center + eye_offset - 1, center - eye_offset - 1, 
                  center + eye_offset + 1, center - eye_offset + 1], fill=(0, 0, 0, 255))
    
    return img

def create_key():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = TILE_SIZE // 2
    
    draw.ellipse([center - 12, center - 18, center + 6, center],
                 fill=(255, 215, 0, 255), outline=(218, 165, 32, 255), width=2)
    draw.ellipse([center - 8, center - 14, center + 2, center - 4],
                 fill=(0, 0, 0, 0))
    
    draw.rectangle([center - 3, center - 2, center + 3, center + 16],
                   fill=(255, 215, 0, 255), outline=(218, 165, 32, 255), width=1)
    
    draw.rectangle([center + 3, center + 8, center + 12, center + 10],
                   fill=(255, 215, 0, 255))
    draw.rectangle([center + 3, center + 14, center + 8, center + 16],
                   fill=(255, 215, 0, 255))
    
    return img

def create_door(locked=True):
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    if locked:
        door_color = (139, 90, 43, 255)
        outline_color = (101, 67, 33, 255)
    else:
        door_color = (160, 120, 80, 255)
        outline_color = (120, 80, 40, 255)
    
    draw.rectangle([4, 2, TILE_SIZE - 4, TILE_SIZE - 2],
                   fill=door_color, outline=outline_color, width=3)
    
    draw.line([TILE_SIZE // 4, 2, TILE_SIZE // 4, TILE_SIZE - 2], fill=outline_color, width=2)
    draw.line([TILE_SIZE * 3 // 4, 2, TILE_SIZE * 3 // 4, TILE_SIZE - 2], fill=outline_color, width=2)
    draw.line([4, TILE_SIZE // 2, TILE_SIZE - 4, TILE_SIZE // 2], fill=outline_color, width=2)
    
    if locked:
        draw.ellipse([TILE_SIZE // 2 - 5, TILE_SIZE // 2 + 5, TILE_SIZE // 2 + 5, TILE_SIZE // 2 + 15],
                     fill=(255, 215, 0, 255), outline=(218, 165, 32, 255), width=1)
    else:
        draw.ellipse([TILE_SIZE // 2 - 5, TILE_SIZE // 2 + 5, TILE_SIZE // 2 + 5, TILE_SIZE // 2 + 15],
                     fill=(169, 169, 169, 255), outline=(128, 128, 128, 255), width=1)
    
    return img

def create_trap():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([2, 2, TILE_SIZE - 2, TILE_SIZE - 2],
                   fill=(200, 180, 160, 255))
    
    spike_count = 5
    spike_width = TILE_SIZE // spike_count
    
    for i in range(spike_count):
        x = i * spike_width + spike_width // 2
        draw.polygon([
            (x - spike_width // 3, TILE_SIZE - 4),
            (x, TILE_SIZE // 4),
            (x + spike_width // 3, TILE_SIZE - 4)
        ], fill=(139, 0, 0, 255), outline=(100, 0, 0, 255))
    
    draw.polygon([
        (TILE_SIZE // 2 - 8, TILE_SIZE - 4),
        (TILE_SIZE // 2, TILE_SIZE // 6),
        (TILE_SIZE // 2 + 8, TILE_SIZE - 4)
    ], fill=(200, 0, 0, 255), outline=(150, 0, 0, 255))
    
    return img

def create_exit():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([2, 2, TILE_SIZE - 2, TILE_SIZE - 2],
                   fill=(0, 100, 0, 255), outline=(0, 150, 0, 255), width=2)
    
    for i in range(TILE_SIZE // 8):
        color = (0, 255 - i * 30, 0, 255)
        draw.rectangle([4 + i, 4 + i, TILE_SIZE - 4 - i, TILE_SIZE - 4 - i],
                       fill=(0, 0, 0, 0), outline=color, width=1)
    
    center = TILE_SIZE // 2
    draw.polygon([
        (center, center - 12),
        (center + 10, center + 5),
        (center, center),
        (center - 10, center + 5)
    ], fill=(255, 255, 0, 255), outline=(218, 165, 32, 255))
    
    return img

def create_background():
    img = Image.new('RGBA', (800, 600), (40, 40, 50, 255))
    draw = ImageDraw.Draw(img)
    
    for x in range(0, 800, 50):
        draw.line([x, 0, x, 600], fill=(50, 50, 60, 255), width=1)
    for y in range(0, 600, 50):
        draw.line([0, y, 800, y], fill=(50, 50, 60, 255), width=1)
    
    return img

def generate_all_assets():
    os.makedirs(IMAGES_DIR, exist_ok=True)
    
    print("正在生成游戏素材...")
    
    wall = create_brick_texture()
    wall.save(os.path.join(IMAGES_DIR, 'wall.png'))
    print("  墙体素材 -> wall.png")
    
    floor = create_floor_texture()
    floor.save(os.path.join(IMAGES_DIR, 'floor.png'))
    print("  地板素材 -> floor.png")
    
    player = create_player()
    player.save(os.path.join(IMAGES_DIR, 'player.png'))
    print("  玩家素材 -> player.png")
    
    key = create_key()
    key.save(os.path.join(IMAGES_DIR, 'key.png'))
    print("  钥匙素材 -> key.png")
    
    door_locked = create_door(locked=True)
    door_locked.save(os.path.join(IMAGES_DIR, 'door_locked.png'))
    print("  锁着的门 -> door_locked.png")
    
    door_open = create_door(locked=False)
    door_open.save(os.path.join(IMAGES_DIR, 'door_open.png'))
    print("  打开的门 -> door_open.png")
    
    trap = create_trap()
    trap.save(os.path.join(IMAGES_DIR, 'trap.png'))
    print("  陷阱素材 -> trap.png")
    
    exit_img = create_exit()
    exit_img.save(os.path.join(IMAGES_DIR, 'exit.png'))
    print("  出口素材 -> exit.png")
    
    bg = create_background()
    bg.save(os.path.join(IMAGES_DIR, 'background.png'))
    print("  背景素材 -> background.png")
    
    print("\n所有素材生成完成！保存在:", IMAGES_DIR)

if __name__ == "__main__":
    generate_all_assets()
