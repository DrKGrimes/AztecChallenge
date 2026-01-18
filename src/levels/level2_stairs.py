"""
Level 2: The Stairs
Player climbs temple stairs while dodging falling blocks.
Vertical scrolling view looking up at the stairs.
"""
import pygame
import random
from typing import List
from .base_level import BaseLevel
from ..entities.player import Player, PlayerAction
from ..core.input_handler import InputHandler
from ..core.state_machine import StateMachine, LevelState
from ..audio.music_player import MusicPlayer
from ..audio.sound_effects import SoundEffects
from ..constants import (
    NATIVE_WIDTH, NATIVE_HEIGHT, BLACK, WHITE, BROWN, ORANGE, GREY,
    DARK_GREY, RED, YELLOW, GREEN, LIGHT_GREY
)


class FallingBlock:
    """A falling stone block"""

    def __init__(self, column: int, y: float, speed: float):
        self.column = column  # 0-4
        self.y = y
        self.speed = speed
        self.width = 30
        self.height = 20
        self.active = True

    def update(self, dt: float):
        """Update block position"""
        self.y += self.speed * dt
        if self.y > NATIVE_HEIGHT + 30:
            self.active = False

    def get_x(self) -> int:
        """Get X position based on column"""
        column_width = (NATIVE_WIDTH - 40) // 5
        return 20 + self.column * column_width + column_width // 2 - self.width // 2

    def collides_with_player(self, player_x: int, player_y: int) -> bool:
        """Check collision with player"""
        x = self.get_x()
        # Simple AABB collision
        if abs(player_x - (x + self.width // 2)) < 20:
            if abs(player_y - self.y) < 25:
                return True
        return False


class Level2Stairs(BaseLevel):
    """Level 2: The Stairs - Climb while dodging falling blocks"""

    LEVEL_NUMBER = 2
    LEVEL_NAME = "THE STAIRS"

    def __init__(self, state_machine: StateMachine, music_player: MusicPlayer,
                 sound_effects: SoundEffects):
        super().__init__(state_machine, music_player, sound_effects)

        self.level_duration = 50.0 * self.duration_mult

        # Player - starts in center column
        self.player_column = 2
        self.player_x = self._column_to_x(2)
        self.player_y = NATIVE_HEIGHT - 40
        self.player = Player(self.player_x, self.player_y)

        # Column movement
        self.target_column = 2
        self.move_cooldown = 0.0

        # Falling blocks
        self.blocks: List[FallingBlock] = []
        self.spawn_timer = 0.0
        self.base_spawn_interval = 1.0 / self.spawn_mult
        self.block_speed = 80 * self.speed_mult

        # Stair scrolling
        self.scroll_offset = 0.0
        self.scroll_speed = 30 * self.speed_mult
        self.stair_height = 15

        # Climb progress
        self.stairs_climbed = 0
        self.total_stairs = 100  # Number of stairs to climb

        self.reset()

    def _column_to_x(self, column: int) -> int:
        """Convert column index to X position"""
        column_width = (NATIVE_WIDTH - 40) // 5
        return 20 + column * column_width + column_width // 2

    def reset(self):
        """Reset level for new attempt"""
        self.progress = 0.0
        self.elapsed_time = 0.0
        self.blocks.clear()
        self.spawn_timer = 1.5
        self.player_column = 2
        self.target_column = 2
        self.player_x = self._column_to_x(2)
        self.move_cooldown = 0.0
        self.scroll_offset = 0.0
        self.stairs_climbed = 0
        self.player.make_invincible(1.5)
        self.state_machine.set_level_state(LevelState.ACTIVE)

    def update(self, dt: float, input_handler: InputHandler):
        """Update level logic"""
        if self.state_machine.level_state != LevelState.ACTIVE:
            return

        # Update progress
        self.elapsed_time += dt
        self.progress = min(1.0, self.stairs_climbed / self.total_stairs)
        self.music.set_intensity(self.progress)

        # Handle column movement
        self.move_cooldown -= dt
        if self.move_cooldown <= 0:
            if input_handler.is_held('left') and self.player_column > 0:
                self.player_column -= 1
                self.move_cooldown = 0.15
            elif input_handler.is_held('right') and self.player_column < 4:
                self.player_column += 1
                self.move_cooldown = 0.15

        # Smooth movement to target column
        target_x = self._column_to_x(self.player_column)
        self.player_x += (target_x - self.player_x) * 10 * dt
        self.player.x = self.player_x

        # Update player animation
        self.player.update(dt)

        # Scroll stairs
        self.scroll_offset += self.scroll_speed * dt
        if self.scroll_offset >= self.stair_height:
            self.scroll_offset -= self.stair_height
            self.stairs_climbed += 1
            self.add_score(5)

        # Spawn blocks
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self._spawn_block()
            # Spawn rate increases with progress
            interval = self.base_spawn_interval * (1.0 - 0.4 * self.progress)
            self.spawn_timer = max(0.3, interval)

        # Update blocks
        for block in self.blocks:
            block.update(dt)

            # Check collision
            if block.active and not self.player.invincible:
                if block.collides_with_player(int(self.player_x), int(self.player_y)):
                    self.player_hit()
                    return

        # Remove inactive blocks
        self.blocks = [b for b in self.blocks if b.active]

        # Check level complete
        if self.stairs_climbed >= self.total_stairs:
            self.level_complete()

    def _spawn_block(self):
        """Spawn a new falling block"""
        # Don't always spawn in player's column (give them a chance)
        if random.random() < 0.3:
            # Spawn in player's column
            column = self.player_column
        else:
            # Random column
            column = random.randint(0, 4)

        # Speed increases with progress
        speed = self.block_speed * (1.0 + 0.5 * self.progress)

        block = FallingBlock(column, -30, speed)
        self.blocks.append(block)

    def render(self, surface: pygame.Surface):
        """Render the level"""
        # Background
        surface.fill((30, 20, 15))

        # Draw stairs
        self._draw_stairs(surface)

        # Draw columns/guide lines
        self._draw_columns(surface)

        # Draw falling blocks
        for block in self.blocks:
            self._draw_block(surface, block)

        # Draw player
        self._draw_player(surface)

        # HUD
        self.render_hud(surface)

        # Progress indicator
        self._draw_climb_progress(surface)

    def _draw_stairs(self, surface: pygame.Surface):
        """Draw the stairs with scrolling effect"""
        num_stairs = NATIVE_HEIGHT // self.stair_height + 2

        for i in range(num_stairs):
            y = int(i * self.stair_height + self.scroll_offset)

            # Alternating stair colors
            if (i + self.stairs_climbed) % 2 == 0:
                color = BROWN
            else:
                color = (80, 50, 30)

            # Draw stair
            pygame.draw.rect(surface, color, (0, y, NATIVE_WIDTH, self.stair_height))

            # Stair edge highlight
            pygame.draw.line(surface, ORANGE, (0, y), (NATIVE_WIDTH, y))

    def _draw_columns(self, surface: pygame.Surface):
        """Draw column guide lines"""
        column_width = (NATIVE_WIDTH - 40) // 5

        for i in range(6):
            x = 20 + i * column_width
            pygame.draw.line(surface, DARK_GREY, (x, 0), (x, NATIVE_HEIGHT), 1)

    def _draw_block(self, surface: pygame.Surface, block: FallingBlock):
        """Draw a falling block"""
        x = block.get_x()
        y = int(block.y)

        # Main block
        pygame.draw.rect(surface, GREY, (x, y, block.width, block.height))

        # Shading
        pygame.draw.rect(surface, LIGHT_GREY, (x, y, block.width, 3))
        pygame.draw.rect(surface, DARK_GREY, (x, y + block.height - 3, block.width, 3))

        # Cracks for visual interest
        pygame.draw.line(surface, DARK_GREY, (x + 5, y + 5), (x + 15, y + 15))
        pygame.draw.line(surface, DARK_GREY, (x + 20, y + 3), (x + 25, y + 12))

    def _draw_player(self, surface: pygame.Surface):
        """Draw the player climbing"""
        x = int(self.player_x)
        y = int(self.player_y)

        # Flicker if invincible
        if self.player.invincible and int(self.player.invincible_timer * 10) % 2 == 0:
            return

        # Simple climbing sprite
        # Body
        pygame.draw.rect(surface, ORANGE, (x - 5, y - 18, 10, 12))
        # Head
        pygame.draw.ellipse(surface, (200, 150, 120), (x - 4, y - 24, 8, 8))
        # Arms (reaching up)
        pygame.draw.rect(surface, (200, 150, 120), (x - 8, y - 22, 3, 8))
        pygame.draw.rect(surface, (200, 150, 120), (x + 5, y - 22, 3, 8))
        # Legs
        frame = int(self.elapsed_time * 8) % 2
        if frame == 0:
            pygame.draw.rect(surface, BROWN, (x - 4, y - 6, 3, 8))
            pygame.draw.rect(surface, BROWN, (x + 1, y - 8, 3, 8))
        else:
            pygame.draw.rect(surface, BROWN, (x - 4, y - 8, 3, 8))
            pygame.draw.rect(surface, BROWN, (x + 1, y - 6, 3, 8))

    def _draw_climb_progress(self, surface: pygame.Surface):
        """Draw climbing progress on the side"""
        bar_height = NATIVE_HEIGHT - 30
        bar_width = 6
        bar_x = NATIVE_WIDTH - 12
        bar_y = 15

        # Background
        pygame.draw.rect(surface, DARK_GREY, (bar_x, bar_y, bar_width, bar_height))

        # Progress fill (fills from bottom)
        fill_height = int(bar_height * self.progress)
        pygame.draw.rect(surface, GREEN,
                         (bar_x, bar_y + bar_height - fill_height, bar_width, fill_height))

        # Border
        pygame.draw.rect(surface, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)

        # Stairs count
        from ..ui.pixel_font import PixelFont
        font = PixelFont(scale=1)
        font.render_at(surface, f"{self.stairs_climbed}", bar_x - 20, bar_y + bar_height + 2, WHITE)
