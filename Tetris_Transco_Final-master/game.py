import random

import pygame

from grid import Grid
from blocks import *


class Game:
    def __init__(self, user_name="", score=0, width=10, height=20):
        self.width = width  # Spielfeld-Breite
        self.height = height  # Spielfeld-Höhe
        self.board = [[0] * self.width for _ in range(self.height)]  # Spielfeld initialisieren
        self.user_name = user_name
        self.grid = Grid()
        self.blocks = [IBlock(), JBlock(), LBlock(), OBlock(), SBlock(), TBlock(), ZBlock()]
        self.current_block = self.get_random_block()
        self.next_block = self.get_random_block()
        self.game_over = False
        self.score = score
        self.zeit = 400
        self.background_blocks = []  # Liste für Hintergrundblöcke

    def spawn_background_block(self):
        """Spawned einen zufälligen Block für den Hintergrund."""
        block_types = [IBlock, JBlock, LBlock, OBlock, SBlock, TBlock, ZBlock]
        block = random.choice(block_types)()  # Zufälliger Block
        block.move(0, random.randint(-5, self.grid.num_cols))  # Zufällige Position
        self.background_blocks.append(block)

    def update_background_blocks(self):
        """Bewegt Hintergrundblöcke und entfernt sie, wenn sie außerhalb des Bildschirms sind."""
        for block in self.background_blocks[:]:
            block.move(1, 0)  # Bewege nach unten
            if block.get_cell_positions()[0].row >= self.grid.num_rows:  # Außerhalb Screen
                self.background_blocks.remove(block)

    def draw_background_blocks(self, screen, grid_margin_x, grid_margin_y):
        """Zeichnet alle Hintergrundblöcke."""
        for block in self.background_blocks:
            block.draw(screen, grid_margin_x, grid_margin_y)
    def update_score(self, lines_cleared):
        if lines_cleared == 1:
            self.score += 100
        elif lines_cleared == 2:
            self.score += 300
        elif lines_cleared == 3:
            self.score += 500
        elif lines_cleared == 4:
            self.score += 700


    def get_random_block(self):
        if len(self.blocks) == 0:
            self.blocks = [IBlock(), JBlock(), LBlock(), OBlock(), SBlock(), TBlock(), ZBlock()]
        block = random.choice(self.blocks)
        self.blocks.remove(block)
        return block

    def move_left(self):
        self.current_block.move(0, -1)
        if not self.block_inside() or not self.block_fits():
            self.current_block.move(0, 1)

    def move_right(self):
        self.current_block.move(0, 1)
        if not self.block_inside() or not self.block_fits():
            self.current_block.move(0, -1)

    def move_down(self):
        self.current_block.move(1, 0)
        if not self.block_inside() or not self.block_fits():
            self.current_block.move(-1, 0)
            self.lock_block()

    def lock_block(self):
        tiles = self.current_block.get_cell_positions()
        for position in tiles:
            self.grid.grid[position.row][position.column] = self.current_block.id
        self.current_block = self.next_block
        self.next_block = self.get_random_block()
        rows_cleared = self.grid.clear_full_rows()
        self.update_score(rows_cleared)
        if not self.block_fits():
            self.game_over = True

    def block_fits(self):
        tiles = self.current_block.get_cell_positions()
        for tile in tiles:
            if not self.grid.is_empty(tile.row, tile.column):
                return False
        return True

    def block_inside(self):
        tiles = self.current_block.get_cell_positions()
        for tile in tiles:
            if not self.grid.is_inside(tile.row, tile.column):
                return False
        return True

    def rotate(self):
        self.current_block.rotate()
        if not self.block_inside() or not self.block_fits():
            self.current_block.undo_rotation()

    def draw(self, screen, grid_margin_x, grid_margin_y):
        font = pygame.font.Font(None, 36)  # Font für den Namen
        user_name_surface = font.render(self.user_name, True, (255, 255, 255))  # Weiß
        screen.blit(user_name_surface, (grid_margin_x + 20, grid_margin_y - 40))  # Position über dem Gitter
        # Zeichne Gitter
        self.grid.draw(screen, grid_margin_x, grid_margin_y)

        # Zeichne den aktuellen Block
        self.current_block.draw(screen, grid_margin_x, grid_margin_y)

        # Zeichne den nächsten Block (abhängig vom Typ des Blocks)
        if self.next_block.id == 3:
            self.next_block.draw(screen, grid_margin_x + 255, grid_margin_y + 290)
        elif self.next_block.id == 4:
            self.next_block.draw(screen, grid_margin_x + 255, grid_margin_y + 280)
        else:
            self.next_block.draw(screen, grid_margin_x + 270, grid_margin_y + 270)

    def reset(self):
        self.grid.reset()
        self.blocks = [IBlock(), JBlock(), LBlock(), OBlock(), SBlock(), TBlock(), ZBlock()]
        self.current_block = self.get_random_block()
        self.next_block = self.get_random_block()
        self.score = 0


    def change_user_name(self, new_name):
        self.user_name = new_name

    def display_user_name(self):
        print(f"{self.user_name}")

    def check_game_over(self):
        for cell in self.board[0]:  # Prüfe die oberste Reihe
            if cell != 0:  # Wenn ein Feld belegt ist
                return True  # Spiel ist vorbei
        return False

