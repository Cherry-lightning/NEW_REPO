#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
俄罗斯方块 (Tetris) - Python 版
使用方向键控制，空格键快速下落
"""

import pygame
import random

# 初始化 pygame
pygame.init()

# 颜色定义 (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
CYAN = (0, 255, 255)      # I
YELLOW = (255, 255, 0)    # O
PURPLE = (128, 0, 128)    # T
GREEN = (0, 255, 0)       # S
RED = (255, 0, 0)         # Z
BLUE = (0, 0, 255)        # J
ORANGE = (255, 165, 0)    # L

# 方块形状定义 (每个形状的旋转状态)
SHAPES = [
    [[1, 1, 1, 1]],                    # I
    [[1, 1], [1, 1]],                  # O
    [[0, 1, 0], [1, 1, 1]],            # T
    [[0, 1, 1], [1, 1, 0]],            # S
    [[1, 1, 0], [0, 1, 1]],            # Z
    [[1, 0, 0], [1, 1, 1]],            # J
    [[0, 0, 1], [1, 1, 1]],            # L
]
SHAPE_COLORS = [CYAN, YELLOW, PURPLE, GREEN, RED, BLUE, ORANGE]

# 游戏配置
CELL_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SCREEN_WIDTH = CELL_SIZE * GRID_WIDTH + 200
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT
FPS = 10


class Tetromino:
    """俄罗斯方块单个形状"""
    def __init__(self, shape_index):
        self.shape_index = shape_index
        self.shape = [row[:] for row in SHAPES[shape_index]]
        self.color = SHAPE_COLORS[shape_index]
        self.x = GRID_WIDTH // 2 - len(self.shape[0]) // 2
        self.y = 0

    def rotate(self):
        """顺时针旋转"""
        self.shape = [list(row) for row in zip(*self.shape[::-1])]

    def get_cells(self):
        """获取当前方块占用的格子坐标"""
        cells = []
        for y, row in enumerate(self.shape):
            for x, cell in enumerate(row):
                if cell:
                    cells.append((self.x + x, self.y + y))
        return cells


class TetrisGame:
    """俄罗斯方块游戏主逻辑"""
    def __init__(self):
        self.grid = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = None
        self.next_piece = None
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.spawn_piece()

    def spawn_piece(self):
        """生成新方块"""
        if self.next_piece is None:
            self.next_piece = Tetromino(random.randint(0, len(SHAPES) - 1))
        self.current_piece = self.next_piece
        self.next_piece = Tetromino(random.randint(0, len(SHAPES) - 1))
        self.current_piece.x = GRID_WIDTH // 2 - len(self.current_piece.shape[0]) // 2
        self.current_piece.y = 0
        if self.collision(self.current_piece):
            self.game_over = True

    def collision(self, piece, offset_x=0, offset_y=0):
        """检测碰撞"""
        for x, y in piece.get_cells():
            nx, ny = x + offset_x, y + offset_y
            if nx < 0 or nx >= GRID_WIDTH or ny >= GRID_HEIGHT:
                return True
            if ny >= 0 and self.grid[ny][nx] is not None:
                return True
        return False

    def lock_piece(self):
        """锁定当前方块到网格"""
        for x, y in self.current_piece.get_cells():
            if 0 <= y < GRID_HEIGHT and 0 <= x < GRID_WIDTH:
                self.grid[y][x] = self.current_piece.color
        self.clear_lines()
        self.spawn_piece()

    def clear_lines(self):
        """消除满行"""
        lines_to_clear = []
        for y in range(GRID_HEIGHT):
            if all(self.grid[y][x] is not None for x in range(GRID_WIDTH)):
                lines_to_clear.append(y)
        for y in lines_to_clear:
            del self.grid[y]
            self.grid.insert(0, [None for _ in range(GRID_WIDTH)])
        if lines_to_clear:
            self.lines_cleared += len(lines_to_clear)
            self.score += [0, 100, 300, 500, 800][min(len(lines_to_clear), 4)] * self.level
            self.level = self.lines_cleared // 10 + 1

    def move(self, dx, dy):
        """移动方块"""
        if self.game_over or self.current_piece is None:
            return
        if not self.collision(self.current_piece, dx, dy):
            self.current_piece.x += dx
            self.current_piece.y += dy
            if dy > 0:
                self.score += 1

    def rotate_piece(self):
        """旋转方块"""
        if self.game_over or self.current_piece is None:
            return
        old_shape = [row[:] for row in self.current_piece.shape]
        self.current_piece.rotate()
        if self.collision(self.current_piece):
            self.current_piece.shape = old_shape

    def hard_drop(self):
        """硬下落（直接落到底）"""
        if self.game_over or self.current_piece is None:
            return
        while not self.collision(self.current_piece, 0, 1):
            self.current_piece.y += 1
            self.score += 2
        self.lock_piece()

    def tick(self):
        """游戏时钟滴答（自然下落）"""
        if self.game_over:
            return
        if not self.collision(self.current_piece, 0, 1):
            self.current_piece.y += 1
        else:
            self.lock_piece()


def draw_cell(screen, x, y, color, padding=1):
    """绘制单个格子"""
    rect = pygame.Rect(
        x * CELL_SIZE + padding,
        y * CELL_SIZE + padding,
        CELL_SIZE - padding * 2,
        CELL_SIZE - padding * 2
    )
    pygame.draw.rect(screen, color, rect)
    # 高光效果
    if color != BLACK and color != GRAY:
        pygame.draw.line(screen, WHITE, rect.topleft, (rect.right, rect.top), 1)
        pygame.draw.line(screen, WHITE, rect.topleft, (rect.left, rect.bottom), 1)


def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("俄罗斯方块 Tetris")
    clock = pygame.time.Clock()
    game = TetrisGame()
    fall_time = 0
    fall_interval = 500  # 毫秒

    font_large = pygame.font.Font(None, 36)
    font_small = pygame.font.Font(None, 24)

    running = True
    while running:
        current_time = pygame.time.get_ticks()
        delta_time = current_time - fall_time

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    game.move(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    game.move(1, 0)
                elif event.key == pygame.K_DOWN:
                    game.move(0, 1)
                elif event.key == pygame.K_UP:
                    game.rotate_piece()
                elif event.key == pygame.K_SPACE:
                    game.hard_drop()
                elif event.key == pygame.K_r and game.game_over:
                    game = TetrisGame()
                    fall_time = current_time

        # 自然下落
        if not game.game_over and delta_time > max(50, fall_interval - game.level * 30):
            game.tick()
            fall_time = current_time

        # 绘制
        screen.fill(BLACK)
        # 网格
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                color = GRAY if game.grid[y][x] is None else game.grid[y][x]
                draw_cell(screen, x, y, color)
        # 当前方块
        if game.current_piece:
            for x, y in game.current_piece.get_cells():
                if y >= 0:
                    draw_cell(screen, x, y, game.current_piece.color)
        # 右侧信息
        info_x = GRID_WIDTH * CELL_SIZE + 20
        score_text = font_large.render(f"分数: {game.score}", True, WHITE)
        level_text = font_small.render(f"等级: {game.level}", True, WHITE)
        lines_text = font_small.render(f"消除: {game.lines_cleared} 行", True, WHITE)
        screen.blit(score_text, (info_x, 30))
        screen.blit(level_text, (info_x, 70))
        screen.blit(lines_text, (info_x, 100))
        # 下一个方块预览（右侧信息区用像素坐标绘制）
        next_label = font_small.render("下一个:", True, WHITE)
        screen.blit(next_label, (info_x, 150))
        if game.next_piece:
            preview_size = 20
            off_px = info_x
            off_py = 180
            for iy, row in enumerate(game.next_piece.shape):
                for ix, cell in enumerate(row):
                    if cell:
                        rect = pygame.Rect(off_px + ix * preview_size, off_py + iy * preview_size,
                                          preview_size - 1, preview_size - 1)
                        pygame.draw.rect(screen, game.next_piece.color, rect)
        if game.game_over:
            over_surf = font_large.render("游戏结束!", True, RED)
            restart_surf = font_small.render("按 R 重新开始", True, WHITE)
            screen.blit(over_surf, (GRID_WIDTH * CELL_SIZE // 2 - 70, GRID_HEIGHT * CELL_SIZE // 2 - 30))
            screen.blit(restart_surf, (GRID_WIDTH * CELL_SIZE // 2 - 60, GRID_HEIGHT * CELL_SIZE // 2 + 10))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
