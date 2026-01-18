"""
Level 6: Floor Traps
Similar to Level 3 but with multiple rooms and higher trap density.
More challenging isometric tile navigation.
"""
import pygame
import random
from typing import List, Set, Tuple, Optional
from .base_level import BaseLevel
from ..core.input_handler import InputHandler
from ..core.state_machine import StateMachine, LevelState
from ..audio.music_player import MusicPlayer
from ..audio.sound_effects import SoundEffects
from ..constants import (
    NATIVE_WIDTH, NATIVE_HEIGHT, BLACK, WHITE, BROWN, ORANGE, GREY,
    DARK_GREY, RED, YELLOW, GREEN, CYAN, PURPLE, BLUE
)


class FloorTile:
    """A floor tile that may be trapped"""

    def __init__(self, grid_x: int, grid_y: int, trapped: bool = False):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.trapped = trapped
        self.revealed = False
        self.is_exit = False
        self.is_entrance = False

    def get_screen_pos(self, offset_x: int, offset_y: int) -> Tuple[int, int]:
        """Convert grid position to isometric screen position"""
        tile_width = 20
        tile_height = 10

        x = offset_x + (self.grid_x - self.grid_y) * (tile_width // 2)
        y = offset_y + (self.grid_x + self.grid_y) * (tile_height // 2)
        return x, y


class Level6FloorTraps(BaseLevel):
    """Level 6: Floor Traps - Navigate multiple trapped rooms"""

    LEVEL_NUMBER = 6
    LEVEL_NAME = "FLOOR TRAPS"

    def __init__(self, state_machine: StateMachine, music_player: MusicPlayer,
                 sound_effects: SoundEffects):
        super().__init__(state_machine, music_player, sound_effects)

        self.level_duration = 120.0 * self.duration_mult

        # Room settings
        self.current_room = 0
        self.total_rooms = 3
        self.rooms: List[List[List[Optional[FloorTile]]]] = []

        # Grid settings (larger than Level 3)
        self.grid_width = 10
        self.grid_height = 8
        self.tiles: List[List[Optional[FloorTile]]] = []

        # Isometric offset
        self.offset_x = NATIVE_WIDTH // 2
        self.offset_y = 30

        # Player position
        self.player_grid_x = 0
        self.player_grid_y = 0
        self.player_target_x = 0
        self.player_target_y = 0
        self.player_jumping = False
        self.jump_progress = 0.0
        self.jump_duration = 0.25

        # Screen position
        self.player_screen_x = 0.0
        self.player_screen_y = 0.0

        # Movement
        self.move_cooldown = 0.0

        # Invincibility
        self.invincible = False
        self.invincible_timer = 0.0

        # Higher trap density than Level 3
        self.trap_chance = 0.25 + 0.08 * (self.state_machine.player_state.phase - 1)

        self._generate_all_rooms()
        self.reset()

    def _generate_all_rooms(self):
        """Generate all room layouts"""
        self.rooms.clear()
        for room_idx in range(self.total_rooms):
            room = self._generate_room(room_idx)
            self.rooms.append(room)

    def _generate_room(self, room_idx: int) -> List[List[Optional[FloorTile]]]:
        """Generate a single room layout"""
        room = []
        trapped_positions: Set[Tuple[int, int]] = set()

        # Entrance and exit positions
        if room_idx == 0:
            entrance_x, entrance_y = 0, 0
        else:
            entrance_x, entrance_y = 0, self.grid_height // 2

        if room_idx == self.total_rooms - 1:
            exit_x, exit_y = self.grid_width - 1, self.grid_height - 1
        else:
            exit_x, exit_y = self.grid_width - 1, self.grid_height // 2

        for y in range(self.grid_height):
            row = []
            for x in range(self.grid_width):
                # Entrance and exit are never trapped
                if (x == entrance_x and y == entrance_y) or (x == exit_x and y == exit_y):
                    trapped = False
                else:
                    # Trap chance increases per room
                    adjusted_chance = self.trap_chance + (room_idx * 0.05)
                    trapped = random.random() < adjusted_chance
                    if trapped:
                        trapped_positions.add((x, y))

                tile = FloorTile(x, y, trapped)
                if x == entrance_x and y == entrance_y:
                    tile.is_entrance = True
                if x == exit_x and y == exit_y:
                    tile.is_exit = True
                row.append(tile)
            room.append(row)

        # Ensure path exists
        self._ensure_room_path(room, entrance_x, entrance_y, exit_x, exit_y)

        return room

    def _ensure_room_path(self, room: List[List[FloorTile]],
                          start_x: int, start_y: int, end_x: int, end_y: int):
        """Ensure a safe path exists in the room"""
        x, y = start_x, start_y
        while x != end_x or y != end_y:
            room[y][x].trapped = False

            if x < end_x and y < end_y:
                if random.random() < 0.5:
                    x += 1
                else:
                    y += 1
            elif x < end_x:
                x += 1
            elif y < end_y:
                y += 1
            else:
                break

    def _load_room(self, room_idx: int):
        """Load a room into the active tiles"""
        if room_idx < len(self.rooms):
            self.tiles = self.rooms[room_idx]
            self.current_room = room_idx

            # Find entrance position
            for y, row in enumerate(self.tiles):
                for x, tile in enumerate(row):
                    if tile and tile.is_entrance:
                        self.player_grid_x = x
                        self.player_grid_y = y
                        screen_pos = tile.get_screen_pos(self.offset_x, self.offset_y)
                        self.player_screen_x = float(screen_pos[0])
                        self.player_screen_y = float(screen_pos[1])
                        return

    def reset(self):
        """Reset level for new attempt"""
        self.progress = 0.0
        self.elapsed_time = 0.0
        self.current_room = 0
        self._load_room(0)
        self.player_jumping = False
        self.jump_progress = 0.0
        self.move_cooldown = 0.0
        self.invincible = True
        self.invincible_timer = 1.5
        self.state_machine.set_level_state(LevelState.ACTIVE)

    def update(self, dt: float, input_handler: InputHandler):
        """Update level logic"""
        if self.state_machine.level_state != LevelState.ACTIVE:
            return

        self.elapsed_time += dt

        # Update invincibility
        if self.invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.invincible = False

        # Calculate progress based on room and position
        room_progress = self.current_room / self.total_rooms
        exit_dist = abs(self.player_grid_x - (self.grid_width - 1)) + \
                    abs(self.player_grid_y - (self.grid_height - 1))
        max_dist = self.grid_width + self.grid_height - 2
        position_progress = (1 - exit_dist / max_dist) / self.total_rooms
        self.progress = room_progress + position_progress
        self.music.set_intensity(self.progress)

        # Handle jumping
        if self.player_jumping:
            self.jump_progress += dt / self.jump_duration
            if self.jump_progress >= 1.0:
                self.jump_progress = 1.0
                self.player_jumping = False

                # Land on target tile
                self.player_grid_x = self.player_target_x
                self.player_grid_y = self.player_target_y

                tile = self.tiles[self.player_grid_y][self.player_grid_x]
                if tile:
                    if tile.trapped and not self.invincible:
                        tile.revealed = True
                        self.player_hit()
                        return

                    if tile.is_exit:
                        if self.current_room >= self.total_rooms - 1:
                            self.level_complete()
                        else:
                            self._load_room(self.current_room + 1)
                            self.add_score(100)
                        return

                self.add_score(5)

            # Interpolate position
            start_tile = self.tiles[self.player_grid_y][self.player_grid_x]
            end_tile = self.tiles[self.player_target_y][self.player_target_x]
            if start_tile and end_tile:
                start_pos = start_tile.get_screen_pos(self.offset_x, self.offset_y)
                end_pos = end_tile.get_screen_pos(self.offset_x, self.offset_y)
                self.player_screen_x = start_pos[0] + (end_pos[0] - start_pos[0]) * self.jump_progress
                self.player_screen_y = start_pos[1] + (end_pos[1] - start_pos[1]) * self.jump_progress

        else:
            # Handle movement
            self.move_cooldown -= dt
            if self.move_cooldown <= 0:
                dx, dy = 0, 0

                if input_handler.was_pressed('up'):
                    dy = -1
                elif input_handler.was_pressed('down'):
                    dy = 1
                elif input_handler.was_pressed('left'):
                    dx = -1
                elif input_handler.was_pressed('right'):
                    dx = 1

                if dx != 0 or dy != 0:
                    new_x = self.player_grid_x + dx
                    new_y = self.player_grid_y + dy

                    if 0 <= new_x < self.grid_width and 0 <= new_y < self.grid_height:
                        self.player_target_x = new_x
                        self.player_target_y = new_y
                        self.player_jumping = True
                        self.jump_progress = 0.0
                        self.move_cooldown = 0.1
                        self.sfx.play('jump')

    def render(self, surface: pygame.Surface):
        """Render the level"""
        # Dark dungeon background
        surface.fill((15, 12, 20))

        # Draw room indicator
        self._draw_room_indicator(surface)

        # Draw tiles
        for y in range(self.grid_height):
            for x in range(self.grid_width):
                tile = self.tiles[y][x]
                if tile:
                    self._draw_tile(surface, tile)

        # Draw player
        self._draw_player(surface)

        # HUD
        self.render_hud(surface)

    def _draw_room_indicator(self, surface: pygame.Surface):
        """Draw which room we're in"""
        from ..ui.pixel_font import PixelFont
        font = PixelFont(scale=1)

        text = f"ROOM {self.current_room + 1}/{self.total_rooms}"
        font.render_centered(surface, text, 12, CYAN)

    def _draw_tile(self, surface: pygame.Surface, tile: FloorTile):
        """Draw an isometric tile"""
        x, y = tile.get_screen_pos(self.offset_x, self.offset_y)

        tile_width = 20
        tile_height = 10

        points = [
            (x, y - tile_height // 2),
            (x + tile_width // 2, y),
            (x, y + tile_height // 2),
            (x - tile_width // 2, y),
        ]

        # Determine color
        if tile.is_exit:
            color = GREEN
            border = YELLOW
        elif tile.is_entrance:
            color = CYAN
            border = WHITE
        elif tile.revealed and tile.trapped:
            color = RED
            border = ORANGE
        elif tile.grid_x == self.player_grid_x and tile.grid_y == self.player_grid_y:
            color = (80, 70, 100)
            border = WHITE
        else:
            # Darker checkerboard
            if (tile.grid_x + tile.grid_y) % 2 == 0:
                color = (45, 35, 55)
            else:
                color = (35, 28, 45)
            border = (60, 50, 70)

        pygame.draw.polygon(surface, color, points)
        pygame.draw.polygon(surface, border, points, 1)

        # Special markers
        if tile.is_exit:
            pygame.draw.polygon(surface, YELLOW, [
                (x, y - 3),
                (x + 3, y + 2),
                (x - 3, y + 2)
            ])

    def _draw_player(self, surface: pygame.Surface):
        """Draw the player"""
        # Flicker when invincible
        if self.invincible and int(self.invincible_timer * 10) % 2 == 0:
            return

        x = int(self.player_screen_x)
        y = int(self.player_screen_y)

        # Jump height
        if self.player_jumping:
            jump_height = 12 * (1 - (2 * self.jump_progress - 1) ** 2)
            y -= int(jump_height)

        # Shadow
        pygame.draw.ellipse(surface, (20, 16, 26), (x - 5, y - 1, 10, 5))

        # Body
        pygame.draw.rect(surface, ORANGE, (x - 3, y - 14, 6, 9))

        # Head
        pygame.draw.ellipse(surface, (180, 140, 110), (x - 3, y - 19, 6, 6))

        # Arms
        if self.player_jumping:
            pygame.draw.rect(surface, (180, 140, 110), (x - 5, y - 17, 2, 5))
            pygame.draw.rect(surface, (180, 140, 110), (x + 3, y - 17, 2, 5))
        else:
            pygame.draw.rect(surface, (180, 140, 110), (x - 5, y - 12, 2, 5))
            pygame.draw.rect(surface, (180, 140, 110), (x + 3, y - 12, 2, 5))

        # Legs
        pygame.draw.rect(surface, BROWN, (x - 2, y - 5, 2, 5))
        pygame.draw.rect(surface, BROWN, (x, y - 5, 2, 5))
