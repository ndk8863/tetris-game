import pygame
import random

# 初期化
pygame.init()

# 色の定義
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
COLORS = [
    (0, 255, 255),    # I - シアン
    (255, 255, 0),    # O - 黄色
    (128, 0, 128),    # T - 紫
    (0, 255, 0),      # S - 緑
    (255, 0, 0),      # Z - 赤
    (0, 0, 255),      # J - 青
    (255, 165, 0),    # L - オレンジ
]

# テトリミノの形状定義
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 1], [1, 1]],  # O
    [[0, 1, 0], [1, 1, 1]],  # T
    [[0, 1, 1], [1, 1, 0]],  # S
    [[1, 1, 0], [0, 1, 1]],  # Z
    [[1, 0, 0], [1, 1, 1]],  # J
    [[0, 0, 1], [1, 1, 1]],  # L
]

# ゲーム設定
BLOCK_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SCREEN_WIDTH = BLOCK_SIZE * (GRID_WIDTH + 6)
SCREEN_HEIGHT = BLOCK_SIZE * GRID_HEIGHT
FPS = 60

class Tetromino:
    def __init__(self, shape, color):
        self.shape = shape
        self.color = color
        self.x = GRID_WIDTH // 2 - len(shape[0]) // 2
        self.y = 0

    def rotate(self):
        """テトリミノを90度回転"""
        self.shape = [[self.shape[j][i] for j in range(len(self.shape) - 1, -1, -1)]
                      for i in range(len(self.shape[0]))]

class TetrisGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("テトリス")
        self.clock = pygame.time.Clock()
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = self.new_piece()
        self.next_piece = self.new_piece()
        self.game_over = False
        self.score = 0
        self.fall_time = 0
        self.fall_speed = 500  # ミリ秒
        self.font = pygame.font.Font(None, 36)

    def new_piece(self):
        """新しいテトリミノを生成"""
        shape_idx = random.randint(0, len(SHAPES) - 1)
        return Tetromino(
            [row[:] for row in SHAPES[shape_idx]],
            COLORS[shape_idx]
        )

    def valid_move(self, piece, x, y):
        """移動が有効かチェック"""
        for i, row in enumerate(piece.shape):
            for j, cell in enumerate(row):
                if cell:
                    new_x = x + j
                    new_y = y + i
                    if (new_x < 0 or new_x >= GRID_WIDTH or
                        new_y >= GRID_HEIGHT or
                        (new_y >= 0 and self.grid[new_y][new_x])):
                        return False
        return True

    def merge_piece(self):
        """現在のピースをグリッドに固定"""
        for i, row in enumerate(self.current_piece.shape):
            for j, cell in enumerate(row):
                if cell and self.current_piece.y + i >= 0:
                    self.grid[self.current_piece.y + i][self.current_piece.x + j] = self.current_piece.color

        self.clear_lines()
        self.current_piece = self.next_piece
        self.next_piece = self.new_piece()

        if not self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y):
            self.game_over = True

    def clear_lines(self):
        """完成したラインをクリア"""
        lines_cleared = 0
        new_grid = [row for row in self.grid if any(cell == 0 for cell in row)]
        lines_cleared = GRID_HEIGHT - len(new_grid)

        for _ in range(lines_cleared):
            new_grid.insert(0, [0 for _ in range(GRID_WIDTH)])

        self.grid = new_grid
        self.score += lines_cleared * 100

    def move(self, dx, dy):
        """テトリミノを移動"""
        new_x = self.current_piece.x + dx
        new_y = self.current_piece.y + dy

        if self.valid_move(self.current_piece, new_x, new_y):
            self.current_piece.x = new_x
            self.current_piece.y = new_y
            return True
        return False

    def rotate_piece(self):
        """テトリミノを回転"""
        original_shape = [row[:] for row in self.current_piece.shape]
        self.current_piece.rotate()

        if not self.valid_move(self.current_piece, self.current_piece.x, self.current_piece.y):
            self.current_piece.shape = original_shape

    def hard_drop(self):
        """一気に落下"""
        while self.move(0, 1):
            pass
        self.merge_piece()

    def draw_grid(self):
        """グリッドを描画"""
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x]:
                    pygame.draw.rect(self.screen, self.grid[y][x],
                                   (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
                    pygame.draw.rect(self.screen, BLACK,
                                   (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE), 1)

    def draw_piece(self, piece, offset_x=0, offset_y=0):
        """テトリミノを描画"""
        for i, row in enumerate(piece.shape):
            for j, cell in enumerate(row):
                if cell:
                    x = (piece.x + j + offset_x) * BLOCK_SIZE
                    y = (piece.y + i + offset_y) * BLOCK_SIZE
                    pygame.draw.rect(self.screen, piece.color,
                                   (x, y, BLOCK_SIZE, BLOCK_SIZE))
                    pygame.draw.rect(self.screen, BLACK,
                                   (x, y, BLOCK_SIZE, BLOCK_SIZE), 1)

    def draw_next_piece(self):
        """次のピースを表示"""
        text = self.font.render("Next:", True, WHITE)
        self.screen.blit(text, (GRID_WIDTH * BLOCK_SIZE + 10, 50))

        for i, row in enumerate(self.next_piece.shape):
            for j, cell in enumerate(row):
                if cell:
                    x = (GRID_WIDTH + 1 + j) * BLOCK_SIZE
                    y = (3 + i) * BLOCK_SIZE
                    pygame.draw.rect(self.screen, self.next_piece.color,
                                   (x, y, BLOCK_SIZE, BLOCK_SIZE))
                    pygame.draw.rect(self.screen, BLACK,
                                   (x, y, BLOCK_SIZE, BLOCK_SIZE), 1)

    def draw_score(self):
        """スコアを表示"""
        text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(text, (GRID_WIDTH * BLOCK_SIZE + 10, 200))

    def draw(self):
        """画面全体を描画"""
        self.screen.fill(BLACK)

        # グリッドの枠線
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(self.screen, GRAY,
                           (x * BLOCK_SIZE, 0),
                           (x * BLOCK_SIZE, GRID_HEIGHT * BLOCK_SIZE))
        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(self.screen, GRAY,
                           (0, y * BLOCK_SIZE),
                           (GRID_WIDTH * BLOCK_SIZE, y * BLOCK_SIZE))

        self.draw_grid()
        self.draw_piece(self.current_piece)
        self.draw_next_piece()
        self.draw_score()

        if self.game_over:
            game_over_text = self.font.render("GAME OVER", True, WHITE)
            restart_text = self.font.render("Press R to Restart", True, WHITE)
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 3, SCREEN_HEIGHT // 2))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 3, SCREEN_HEIGHT // 2 + 40))
            self.screen.blit(game_over_text, text_rect)
            self.screen.blit(restart_text, restart_rect)

        pygame.display.flip()

    def run(self):
        """ゲームメインループ"""
        running = True

        while running:
            self.fall_time += self.clock.get_rawtime()
            self.clock.tick(FPS)

            # 自動落下
            if not self.game_over and self.fall_time >= self.fall_speed:
                self.fall_time = 0
                if not self.move(0, 1):
                    self.merge_piece()

            # イベント処理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.KEYDOWN:
                    if self.game_over and event.key == pygame.K_r:
                        self.__init__()

                    if not self.game_over:
                        if event.key == pygame.K_LEFT:
                            self.move(-1, 0)
                        elif event.key == pygame.K_RIGHT:
                            self.move(1, 0)
                        elif event.key == pygame.K_DOWN:
                            self.move(0, 1)
                        elif event.key == pygame.K_UP:
                            self.rotate_piece()
                        elif event.key == pygame.K_SPACE:
                            self.hard_drop()

            self.draw()

        pygame.quit()

if __name__ == "__main__":
    game = TetrisGame()
    game.run()
