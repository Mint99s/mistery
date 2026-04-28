# -*- coding: utf-8 -*-
import sys
import os

src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)))
if src_path not in sys.path:
    sys.path.insert(0, src_path)

try:
    import pygame
except ImportError:
    print("错误: 未安装 pygame 库")
    print("请运行: pip install pygame")
    sys.exit(1)

try:
    from src.game import Game
except ImportError as e:
    print(f"错误: 无法导入游戏模块: {e}")
    sys.exit(1)

def main():
    print("=" * 50)
    print("迷宫逃脱游戏 - Maze Escape")
    print("=" * 50)
    print("\n游戏说明:")
    print("  - 使用 方向键 或 WASD 控制移动")
    print("  - 收集 钥匙 打开锁着的门")
    print("  - 避开 陷阱")
    print("  - 在时间结束前到达 出口")
    print("  - 按 ESC 键暂停游戏")
    print("\n" + "=" * 50)
    print("正在启动游戏...")
    print("=" * 50 + "\n")
    
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"游戏运行时出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
