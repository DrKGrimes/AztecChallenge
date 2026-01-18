"""
Level 7: The Bridge
Auto-scrolling side view where player runs across a bridge with gaps.
Must jump with correct height to clear gaps of different sizes.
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
    DARK_GREY, RED, YELLOW, GREEN, CYAN, BLUE, LIGHT_GREY
)


class BridgeGap:
    """A gap in the bridge"""

    def __init__(self, x: float, width: int):
        self.x = x
        self.width = width  # 1, 2, or 3 tiles
        self.tile_width = 24
        self.actual_width = width * self.tile_width
        self.passed = False

    def get_required_jump(self) -> str:
        """Get the required jump type for this gap"""
        if self.width == 1:
            return 'low'
        elif self.width == 2:
            return 'medium'
        else:
            return 'high'


class Level7Bridge(BaseLevel):
    """Level 7: The Bridge - Jump gaps of varying sizes"""

    LEVEL_NUMBER = 7
    LEVEL_NAME = "THE BRIDGE"

    def __init__(self, state_machine: StateMachine, music_player: MusicPlayer,
                 sound_effects: SoundEffects):
        super().__init__(state_machine, music_player, sound_effects)

        self.level_duration = 120.0 * self.duration_mult  # ~2 minutes

        # Player setup
        self.player_x = 80
        self.ground_y = NATIVE_HEIGHT - 50
        self.player = Player(self.player_x, self.ground_y)

        # Jumping
        self.is_jumping = False
        self.jump_type = None  # 'low', 'medium', 'high'
        self.jump_height = 0.0
        self.jump_timer = 0.0
        self.jump_duration = 0.5
        self.jump_distance = 0.0  # Horizontal distance covered

        # Jump parameters
        self.jump_heights = {'low': 20, 'medium': 35, 'high': 50}
        self.jump_distances = {'low': 30, 'medium': 55, 'high': 85}

        # Bridge and gaps
        self.gaps: List[BridgeGap] = []
        self.scroll_speed = 80 * self.speed_mult
        self.tile_width = 24

        # Gap spawning
        self.spawn_timer = 0.0
        self.min_gap_spacing = 80
        self.last_gap_x = NATIVE_WIDTH + 100

        # Background scrolling
        self.bg_offset = 0.0
        self.bridge_offset = 0.0

        self.reset()

    def reset(self):
        """Reset level for new attempt"""
        self.progress = 0.0
        self.elapsed_time = 0.0
        self.gaps.clear()
        self.is_jumping = False
        self.jump_type = None
        self.jump_height = 0.0
        self.jump_timer = 0.0
        self.jump_distance = 0.0
        self.spawn_timer = 2.0  # Initial delay
        self.last_gap_x = NATIVE_WIDTH + 100
        self.player.make_invincible(1.5)
        self.state_machine.set_level_state(LevelState.ACTIVE)

    def update(self, dt: float, input_handler: InputHandler):
        """Update level logic"""
        if self.state_machine.level_state != LevelState.ACTIVE:
            return

        # Update progress
        self.update_progress(dt)

        # Background scrolling
        self.bg_offset = (self.bg_offset + self.scroll_speed * 0.3 * dt) % 100
        self.bridge_offset = (self.bridge_offset + self.scroll_speed * dt) % self.tile_width

        # Handle jump input
        if not self.is_jumping:
            if input_handler.was_pressed('down'):
                self._start_jump('low')
            elif input_handler.was_pressed('left'):
                self._start_jump('medium')
            elif input_handler.was_pressed('up'):
                self._start_jump('high')

        # Update jump
        if self.is_jumping:
            self.jump_timer += dt
            t = self.jump_timer / self.jump_duration

            if t < 1.0:
                # Parabolic arc
                max_height = self.jump_heights[self.jump_type]
                max_distance = self.jump_distances[self.jump_type]
                self.jump_height = max_height * (1 - (2 * t - 1) ** 2)
                self.jump_distance = max_distance * t
            else:
                self.is_jumping = False
                self.jump_height = 0.0
                self.jump_distance = 0.0
                self.jump_timer = 0.0
                self.jump_type = None

        # Update player animation
        self.player.update(dt)

        # Spawn gaps
        self.spawn_timer -= dt
        if self.spawn_timer <= 0 and self.last_gap_x < NATIVE_WIDTH - self.min_gap_spacing:
            self._spawn_gap()
            # Decrease spawn interval as level progresses
            interval = 2.0 - 1.0 * self.progress
            self.spawn_timer = max(0.8, interval / self.speed_mult)

        # Update gaps
        for gap in self.gaps:
            gap.x -= self.scroll_speed * dt

            # Check if player is over the gap
            if not gap.passed and not self.player.invincible:
                player_x = self.player_x + self.jump_distance
                gap_start = gap.x
                gap_end = gap.x + gap.actual_width

                # Check if player is over the gap
                if gap_start < player_x < gap_end:
                    # Check if player jumped correctly
                    if not self.is_jumping:
                        # Fell into gap
                        self.player_hit()
                        return
                    else:
                        # Check if jump type is sufficient
                        required = gap.get_required_jump()
                        jump_ok = False

                        if required == 'low':
                            jump_ok = True  # Any jump works
                        elif required == 'medium':
                            jump_ok = self.jump_type in ['medium', 'high']
                        else:  # high
                            jump_ok = self.jump_type == 'high'

                        # Also need enough height at this point
                        if jump_ok and self.jump_height < 10:
                            jump_ok = False

                        if not jump_ok:
                            self.player_hit()
                            return

                # Mark gap as passed when player clears it
                if player_x > gap_end + 10:
                    gap.passed = True
                    self.add_score(25 * gap.width)

        # Update last gap position
        if self.gaps:
            self.last_gap_x = max(g.x + g.actual_width for g in self.gaps)
        else:
            self.last_gap_x = 0

        # Remove off-screen gaps
        self.gaps = [g for g in self.gaps if g.x + g.actual_width > -20]

        # Score for surviving
        if int(self.elapsed_time) > int(self.elapsed_time - dt):
            self.add_score(10)

        # Check level complete
        if self.progress >= 1.0:
            self.level_complete()

    def _start_jump(self, jump_type: str):
        """Start a jump of the specified type"""
        self.is_jumping = True
        self.jump_type = jump_type
        self.jump_timer = 0.0
        self.jump_distance = 0.0
        self.sfx.play('jump')

    def _spawn_gap(self):
        """Spawn a new gap in the bridge"""
        # Gap width varies (1, 2, or 3 tiles)
        # Larger gaps become more common as level progresses
        if self.progress < 0.3:
            weights = [0.6, 0.3, 0.1]
        elif self.progress < 0.6:
            weights = [0.4, 0.4, 0.2]
        else:
            weights = [0.3, 0.3, 0.4]

        width = random.choices([1, 2, 3], weights=weights)[0]

        gap = BridgeGap(NATIVE_WIDTH + 20, width)
        self.gaps.append(gap)

    def render(self, surface: pygame.Surface):
        """Render the level"""
        # Sky gradient
        self._draw_sky(surface)

        # Mountains in background
        self._draw_mountains(surface)

        # Draw the bridge
        self._draw_bridge(surface)

        # Draw gaps (actually draw the absence of bridge)
        # Handled in _draw_bridge

        # Draw player
        self._draw_player(surface)

        # Draw jump indicators
        self._draw_jump_hints(surface)

        # HUD
        self.render_hud(surface)

        # Timer
        remaining = max(0, self.level_duration - self.elapsed_time)
        from ..ui.pixel_font import PixelFont
        font = PixelFont(scale=1)
        font.render_centered(surface, f"TIME: {int(remaining)}", NATIVE_HEIGHT - 10, YELLOW)

    def _draw_sky(self, surface: pygame.Surface):
        """Draw sky gradient"""
        for y in range(self.ground_y - 20):
            t = y / (self.ground_y - 20)
            color = (
                int(30 + 50 * t),
                int(50 + 80 * t),
                int(100 + 80 * t)
            )
            pygame.draw.line(surface, color, (0, y), (NATIVE_WIDTH, y))

    def _draw_mountains(self, surface: pygame.Surface):
        """Draw background mountains"""
        # Distant mountains
        for i in range(5):
            x = int((i * 100 - self.bg_offset * 0.5) % (NATIVE_WIDTH + 100) - 50)
            height = 40 + (i % 3) * 15
            points = [
                (x, self.ground_y - 20),
                (x + 50, self.ground_y - 20 - height),
                (x + 100, self.ground_y - 20)
            ]
            color = (40 + i * 5, 50 + i * 5, 70 + i * 5)
            pygame.draw.polygon(surface, color, points)

    def _draw_bridge(self, surface: pygame.Surface):
        """Draw the bridge with gaps"""
        bridge_y = self.ground_y
        bridge_height = 30

        # Create list of solid sections
        solid_sections = []
        current_start = -self.tile_width
        gap_positions = [(g.x, g.x + g.actual_width) for g in self.gaps]

        for gap_start, gap_end in sorted(gap_positions):
            if gap_start > current_start:
                solid_sections.append((current_start, gap_start))
            current_start = gap_end

        solid_sections.append((current_start, NATIVE_WIDTH + self.tile_width))

        # Draw solid bridge sections
        for start_x, end_x in solid_sections:
            if end_x <= 0 or start_x >= NATIVE_WIDTH:
                continue

            draw_start = max(0, int(start_x))
            draw_end = min(NATIVE_WIDTH, int(end_x))

            # Bridge surface
            pygame.draw.rect(surface, BROWN,
                             (draw_start, bridge_y, draw_end - draw_start, 8))

            # Bridge supports
            pygame.draw.rect(surface, DARK_GREY,
                             (draw_start, bridge_y + 8, draw_end - draw_start, bridge_height - 8))

            # Planks pattern
            plank_x = int(-self.bridge_offset)
            while plank_x < draw_end:
                if plank_x >= draw_start:
                    pygame.draw.line(surface, (100, 70, 50),
                                     (plank_x, bridge_y), (plank_x, bridge_y + 7), 1)
                plank_x += self.tile_width

        # Draw gaps (show the abyss)
        for gap in self.gaps:
            if gap.x < NATIVE_WIDTH and gap.x + gap.actual_width > 0:
                draw_x = max(0, int(gap.x))
                draw_width = min(int(gap.x + gap.actual_width), NATIVE_WIDTH) - draw_x
                pygame.draw.rect(surface, (10, 5, 15),
                                 (draw_x, bridge_y, draw_width, bridge_height + 20))

                # Gap indicator
                indicator_color = [YELLOW, ORANGE, RED][gap.width - 1]
                pygame.draw.rect(surface, indicator_color,
                                 (draw_x, bridge_y - 3, draw_width, 2))

    def _draw_player(self, surface: pygame.Surface):
        """Draw the player"""
        x = int(self.player_x + self.jump_distance)
        y = int(self.ground_y - self.jump_height)

        # Flicker if invincible
        if self.player.invincible and int(self.player.invincible_timer * 10) % 2 == 0:
            return

        frame = int(self.elapsed_time * 10) % 4

        if self.is_jumping:
            # Jumping pose
            pygame.draw.rect(surface, ORANGE, (x - 4, y - 16, 8, 10))
            pygame.draw.ellipse(surface, (200, 150, 120), (x - 3, y - 22, 6, 6))
            # Arms forward
            pygame.draw.rect(surface, (200, 150, 120), (x + 3, y - 18, 5, 2))
            # Legs tucked
            pygame.draw.rect(surface, BROWN, (x - 2, y - 6, 4, 4))
        else:
            # Running animation
            pygame.draw.rect(surface, ORANGE, (x - 4, y - 16, 8, 10))
            pygame.draw.ellipse(surface, (200, 150, 120), (x - 3, y - 22, 6, 6))
            # Arms
            arm_offset = [-2, 0, 2, 0][frame]
            pygame.draw.rect(surface, (200, 150, 120), (x - 6 + arm_offset, y - 14, 3, 5))
            pygame.draw.rect(surface, (200, 150, 120), (x + 4 - arm_offset, y - 14, 3, 5))
            # Legs
            leg_offset = [0, 2, 0, -2][frame]
            pygame.draw.rect(surface, BROWN, (x - 3, y - 6, 3, 6 + leg_offset))
            pygame.draw.rect(surface, BROWN, (x + 1, y - 6, 3, 6 - leg_offset))

    def _draw_jump_hints(self, surface: pygame.Surface):
        """Draw jump control hints"""
        from ..ui.pixel_font import PixelFont
        font = PixelFont(scale=1)

        # Control legend at bottom
        y_base = NATIVE_HEIGHT - 22

        # Low jump (DOWN)
        pygame.draw.rect(surface, YELLOW, (20, y_base, 6, 4))
        font.render_at(surface, "LOW", 28, y_base - 2, YELLOW)

        # Medium jump (LEFT)
        pygame.draw.rect(surface, ORANGE, (70, y_base, 6, 4))
        font.render_at(surface, "MED", 78, y_base - 2, ORANGE)

        # High jump (UP)
        pygame.draw.rect(surface, RED, (120, y_base, 6, 4))
        font.render_at(surface, "HIGH", 128, y_base - 2, RED)
