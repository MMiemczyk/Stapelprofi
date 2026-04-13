import pygame
from colors import Colors
from position import Position


class Block:
    def __init__(self, id):
        self.id = id
        self.cells = {}
        self.cell_size = 30
        self.row_offset = 0
        self.column_offset = 0
        self.rotation_state = 0
        self.colors = Colors.get_cell_colors()

    def move(self, rows, columns):
        self.row_offset += rows
        self.column_offset += columns

    def get_cell_positions(self):
        """Berechnet die aktuelle Position der Zellen im Block."""
        # Sicherstellen, dass rotation_state gültig ist
        if self.rotation_state not in self.cells:
            raise ValueError(f"Ungültiger rotations_state: {self.rotation_state}")

        tiles = self.cells[self.rotation_state]  # Aktuelle Rotationszellen ermitteln
        moved_tiles = []
        for position in tiles:
            # Neue Position basierend auf Offsets berechnen
            position = Position(position.row + self.row_offset, position.column + self.column_offset)
            moved_tiles.append(position)
        return moved_tiles

    def draw(self, screen, grid_margin_x, grid_margin_y):
        """Zeichnet den Block auf dem Bildschirm."""
        tiles = self.get_cell_positions()
        for tile in tiles:
            tile_rect = pygame.Rect(
                grid_margin_x + tile.column * self.cell_size,
                grid_margin_y + tile.row * self.cell_size,
                self.cell_size - 1,
                self.cell_size - 1
            )
            pygame.draw.rect(screen, self.colors[self.id], tile_rect)

    def rotate(self):
        """Rotiert den Block im Uhrzeigersinn."""
        self.rotation_state = (self.rotation_state + 1) % len(self.cells)

    def undo_rotation(self):
        """Rotiert den Block gegen den Uhrzeigersinn."""
        self.rotation_state = (self.rotation_state - 1) % len(self.cells)