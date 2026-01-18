"""
Level 3: The Temple (Hopaztec)
Player jumps from tile to tile on an isometric grid.
Some tiles are trapped - player must memorize and avoid them.
"""
import pygame
import random
from typing import List, Set, Tuple, Optional
from .base_level import BaseLevel
from ..entities.player import Player, PlayerAction
from ..core.input_handler import InputHandler
from ..core.state_machine import StateMachine, LevelState
from ..audio.music_player import MusicPlayer
from ..audio.sound_effects import SoundEffects
from ..constants import (
    NATIVE_WIDTH, NATIVE_HEIGHT, BLACK, WHITE, BROWN, ORANGE, GREY,
    DARK_GREY, RED, YELLOW, GREEN, CYAN, PURPLE, BLUE
)


class Tile:
    """A floor tile that may be trapped"""

    def __init__(self, grid_x: int, grid_y: int, trapped: bool = False):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.trapped = trapped
        self.revealed = False  # Trap revealed after player dies on it
        self.is_exit = False

    def get_screen_pos(self, offset_x: int, offset_y: int) -> Tuple[int, int]:
        """Convert grid position to isometric screen position"""
        tile_width = 24
        tile_height = 12

        x = offset_x + (self.grid_x - self.grid_y) * (tile_width // 2)
        y = offset_y + (self.grid_x + self.grid_y) * (tile_height // 2)
        return x, y


class Level3Temple(BaseLevel):
    """Level 3: The Temple - Navigate trapped tile maze"""

    LEVEL_NUMBER = 3
    LEVEL_NAME = "THE TEMPLE"

    def __init__(self, state_machine: StateMachine, music_player: MusicPlayer,
                 sound_effects: SoundEffects):
        super().__init__(state_machine, music_player, sound_effects)

        self.level_duration = 90.0  # Time-based but really about reaching exit

        # Grid settings
        self.grid_width = 8
        self.grid_height = 8
        self.tiles: List[List[Optional[Tile]]] = []

        # Isometric offset (center the grid)
        self.offset_x = NATIVE_WIDTH // 2
        self.offset_y = 40

        # Player grid position
        self.player_grid_x = 0
        self.player_grid_y = 0
        self.player_target_x = 0
        self.player_target_y = 0
        self.player_jumping = False
        self.jump_progress = 0.0
        self.jump_duration = 0.3

        # Player screen position
        self.player_screen_x = 0.0
        self.player_screen_y = 0.0

        # Exit position
        self.exit_x = self.grid_width - 1
        self.exit_y = self.grid_height - 1

        # Movement cooldown
        self.move_cooldown = 0.0

        # Trap density based on phase
        self.trap_chance = 0.2 + 0.05 * (self.state_machine.player_state.phase - 1)

        self._generate_grid()
        self.reset()

    def _generate_grid(self):
        """Generate the tile grid with random traps"""
        self.tiles = []
        trapped_positions: Set[Tuple[int, int]] = set()

        # Decide which tiles are trapped (but ensure path exists)
        for y in range(self.grid_height):
            row = []
            for x in range(self.grid_width):
                # Start and exit are never trapped
                if (x == 0 and y == 0) or (x == self.exit_x and y == self.exit_y):
                    trapped = False
                else:
                    trapped = random.random() < self.trap_chance
                    if trapped:
                        trapped_positions.add((x, y))

                tile = Tile(x, y, trapped)
                if x == self.exit_x and y == self.exit_y:
                    tile.is_exit = True
                row.append(tile)
            self.tiles.append(row)

        # Ensure there's at least one safe path (simple check)
        # This is a simplified version - a real game would use pathfinding
        self._ensure_path_exists(trapped_positions)

    def _ensure_path_exists(self, trapped: Set[Tuple[int, int]]):
        """Ensure at least one path from start to exit exists"""
        # Create a simple diagonal path that's guaranteed safe
        x, y = 0, 0
        while x < self.exit_x or y < self.exit_y:
            if (x, y) in trapped:
                self.tiles[y][x].trapped = False

            # Move toward exit
            if x < self.exit_x and y < self.exit_y:
                if random.random() < 0.5:
                    x += 1
                else:
                    y += 1
            elif x < self.exit_x:
                x += 1
            else:
                y += 1

    def reset(self):
        """Reset level for new attempt"""
        self.progress = 0.0
        self.elapsed_time = 0.0
        self.player_grid_x = 0
        self.player_grid_y = 0
        self.player_target_x = 0
        self.player_target_y = 0
        self.player_jumping = False
        self.jump_progress = 0.0
        self.move_cooldown = 0.0

        # Update player screen position
        screen_pos = self.tiles[0][0].get_screen_pos(self.offset_x, self.offset_y)
        self.player_screen_x = float(screen_pos[0])
        self.player_screen_y = float(screen_pos[1])

        # Don't reset trap revelations - they persist across deaths
        self.state_machine.set_level_state(LevelState.ACTIVE)

    def _regenerate_on_complete_failure(self):
        """Regenerate grid if player loses all lives"""
        # Reset revealed traps and generate new layout
        self._generate_grid()

    def update(self, dt: float, input_handler: InputHandler):
        """Update level logic"""
        if self.state_machine.level_state != LevelState.ACTIVE:
            return

        self.elapsed_time += dt

        # Calculate progress based on distance to exit
        max_dist = self.grid_width + self.grid_height - 2
        current_dist = abs(self.player_grid_x - self.exit_x) + abs(self.player_grid_y - self.exit_y)
        self.progress = 1.0 - (current_dist / max_dist)
        self.music.set_intensity(self.progress)

        # Handle jumping animation
        if self.player_jumping:
            self.jump_progress += dt / self.jump_duration
            if self.jump_progress >= 1.0:
                self.jump_progress = 1.0
                self.player_jumping = False

                # Land on target tile
                self.player_grid_x = self.player_target_x
                self.player_grid_y = self.player_target_y

                # Check for trap
                tile = self.tiles[self.player_grid_y][self.player_grid_x]
                if tile.trapped:
                    tile.revealed = True
                    self.player_hit()
                    return

                # Check for exit
                if tile.is_exit:
                    self.level_complete()
                    return

                self.add_score(10)

            # Interpolate screen position
            start_pos = self.tiles[self.player_grid_y][self.player_grid_x].get_screen_pos(
                self.offset_x, self.offset_y)
            end_pos = self.tiles[self.player_target_y][self.player_target_x].get_screen_pos(
                self.offset_x, self.offset_y)

            self.player_screen_x = start_pos[0] + (end_pos[0] - start_pos[0]) * self.jump_progress
            self.player_screen_y = start_pos[1] + (end_pos[1] - start_pos[1]) * self.jump_progress

        else:
            # Handle movement input
            self.move_cooldown -= dt
            if self.move_cooldown <= 0:
                dx, dy = 0, 0

                # Isometric movement mapping
                # UP = move up-right on grid (+x, -y in screen space)
                # DOWN = move down-left on grid (-x, +y in screen space)
                # LEFT = move up-left on grid (-x, -y... but in iso: -x)
                # RIGHT = move down-right on grid (+x, +y... but in iso: +y)

                if input_handler.was_pressed('up'):
                    dy = -1  # Move up in grid (toward back)
                elif input_handler.was_pressed('down'):
                    dy = 1  # Move down in grid (toward front)
                elif input_handler.was_pressed('left'):
                    dx = -1  # Move left in grid
                elif input_handler.was_pressed('right'):
                    dx = 1  # Move right in grid

                if dx != 0 or dy != 0:
                    new_x = self.player_grid_x + dx
                    new_y = self.player_grid_y + dy

                    # Check bounds
                    if 0 <= new_x < self.grid_width and 0 <= new_y < self.grid_height:
                        self.player_target_x = new_x
                        self.player_target_y = new_y
                        self.player_jumping = True
                        self.jump_progress = 0.0
                        self.move_cooldown = 0.1
                        self.sfx.play('jump')

    def render(self, surface: pygame.Surface):
        """Render the level"""
        # Dark temple background
        surface.fill((20, 15, 25))

        # Draw tiles
        for y in range(self.grid_height):
            for x in range(self.grid_width):
                tile = self.tiles[y][x]
                self._draw_tile(surface, tile)

        # Draw player
        self._draw_player(surface)

        # HUD
        self.render_hud(surface)

        # Instructions
        from ..ui.pixel_font import PixelFont
        font = PixelFont(scale=1)
        font.render_centered(surface, "REACH THE EXIT - AVOID TRAPS!", NATIVE_HEIGHT - 12, GREY)

    def _draw_tile(self, surface: pygame.Surface, tile: Tile):
        """Draw an isometric tile"""
        x, y = tile.get_screen_pos(self.offset_x, self.offset_y)

        tile_width = 24
        tile_height = 12

        # Diamond shape points
        points = [
            (x, y - tile_height // 2),  # Top
            (x + tile_width // 2, y),  # Right
            (x, y + tile_height // 2),  # Bottom
            (x - tile_width // 2, y),  # Left
        ]

        # Determine tile color
        if tile.is_exit:
            color = GREEN
            border_color = YELLOW
        elif tile.revealed and tile.trapped:
            color = RED
            border_color = ORANGE
        elif tile.grid_x == self.player_grid_x and tile.grid_y == self.player_grid_y:
            color = CYAN
            border_color = WHITE
        else:
            # Checkerboard pattern
            if (tile.grid_x + tile.grid_y) % 2 == 0:
                color = (60, 50, 70)
            else:
                color = (50, 40, 60)
            border_color = GREY

        # Draw tile
        pygame.draw.polygon(surface, color, points)
        pygame.draw.polygon(surface, border_color, points, 1)

        # Draw exit marker
        if tile.is_exit:
            pygame.draw.circle(surface, YELLOW, (x, y), 4)

    def _draw_player(self, surface: pygame.Surface):
        """Draw the player"""
        x = int(self.player_screen_x)
        y = int(self.player_screen_y)

        # Jump arc
        if self.player_jumping:
            # Parabolic jump height
            jump_height = 15 * (1 - (2 * self.jump_progress - 1) ** 2)
            y -= int(jump_height)

        # Simple isometric player sprite
        # Shadow
        pygame.draw.ellipse(surface, (30, 25, 35), (x - 6, y - 2, 12, 6))

        # Body
        pygame.draw.rect(surface, ORANGE, (x - 4, y - 16, 8, 10))

        # Head
        pygame.draw.ellipse(surface, (200, 150, 120), (x - 3, y - 22, 6, 6))

        # Arms
        if self.player_jumping:
            # Arms up when jumping
            pygame.draw.rect(surface, (200, 150, 120), (x - 6, y - 20, 2, 6))
            pygame.draw.rect(surface, (200, 150, 120), (x + 4, y - 20, 2, 6))
        else:
            pygame.draw.rect(surface, (200, 150, 120), (x - 6, y - 14, 2, 6))
            pygame.draw.rect(surface, (200, 150, 120), (x + 4, y - 14, 2, 6))

        # Legs
        pygame.draw.rect(surface, BROWN, (x - 3, y - 6, 2, 6))
        pygame.draw.rect(surface, BROWN, (x + 1, y - 6, 2, 6))
