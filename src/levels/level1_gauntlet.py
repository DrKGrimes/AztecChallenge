"""
Level 1: The Gauntlet
Player runs toward a temple while dodging spears thrown from both sides.
Pseudo-3D perspective view from behind the player.
"""
import pygame
import random
import math
from typing import List, Tuple, Dict
from .base_level import BaseLevel
from ..entities.player import Player, PlayerAction
from ..core.input_handler import InputHandler
from ..core.state_machine import StateMachine, LevelState
from ..audio.music_player import MusicPlayer
from ..audio.sound_effects import SoundEffects
from ..constants import (
    NATIVE_WIDTH, NATIVE_HEIGHT, BLACK, WHITE, BLUE, CYAN, BROWN, ORANGE,
    YELLOW, RED, DARK_GREY, GREY, LIGHT_GREY, GREEN, PURPLE
)


class Spear:
    """A spear thrown by an Aztec warrior"""

    def __init__(self, side: str, height: str, speed: float, player_x: int):
        self.side = side  # 'left' or 'right'
        self.height = height  # 'high' or 'low'
        self.speed = speed  # pixels per second
        self.player_x = player_x  # player's x position (center of screen)

        # Start off-screen
        if side == 'left':
            self.x = -30
            self.direction = 1
        else:
            self.x = NATIVE_WIDTH + 30
            self.direction = -1

        self.active = True
        self.passed_player = False  # Track if we've passed the player's position

    def update(self, dt: float):
        """Update spear position - moves horizontally"""
        self.x += self.direction * self.speed * dt

        # Check if spear has passed the player
        if self.side == 'left' and self.x > self.player_x + 20:
            self.passed_player = True
        elif self.side == 'right' and self.x < self.player_x - 20:
            self.passed_player = True

        # Deactivate if off the opposite side of screen
        if self.side == 'left' and self.x > NATIVE_WIDTH + 30:
            self.active = False
        elif self.side == 'right' and self.x < -30:
            self.active = False

    def get_screen_y(self, ground_y: int) -> int:
        """Get Y position on screen based on height"""
        if self.height == 'high':
            # High spears - at head height, need to duck
            return ground_y - 22
        else:
            # Low spears - at leg height, need to jump
            return ground_y - 8

    def collides_with_player(self, player: Player) -> bool:
        """Check if spear hits player"""
        # Already passed or hit
        if self.passed_player:
            return False

        # Check if spear is at player's x position (within hit zone)
        hit_zone = 12
        if abs(self.x - self.player_x) > hit_zone:
            return False

        # Mark as passed so we don't check again
        self.passed_player = True

        # Check if player dodged correctly
        if self.height == 'high' and player.is_ducking:
            return False  # Ducked under high spear
        if self.height == 'low' and player.is_jumping:
            return False  # Jumped over low spear

        return True


class Level1Gauntlet(BaseLevel):
    """Level 1: The Gauntlet - Dodge spears while running toward the temple"""

    LEVEL_NUMBER = 1
    LEVEL_NAME = "THE GAUNTLET"

    def __init__(self, state_machine: StateMachine, music_player: MusicPlayer,
                 sound_effects: SoundEffects):
        super().__init__(state_machine, music_player, sound_effects)

        # Level settings
        self.level_duration = 45.0 * self.duration_mult

        # Player setup - centered at bottom
        self.player = Player(NATIVE_WIDTH // 2, NATIVE_HEIGHT - 30)

        # Perspective settings
        self.horizon = 60
        self.ground_y = NATIVE_HEIGHT - 20

        # Spear spawning
        self.spears: List[Spear] = []
        self.spawn_timer = 0.0
        self.base_spawn_interval = 0.8 / self.spawn_mult
        self.spear_speed = 200 * self.speed_mult  # pixels per second

        # Temple appearance (grows as player approaches)
        self.temple_scale = 0.3

        # Animated warriors on the field
        self.warriors: List[Dict] = []
        self._spawn_warriors()

        # Ground scroll offset for running effect
        self.ground_scroll = 0.0

        # Pre-generate dithered ground pattern
        self.ground_pattern = self._generate_ground_pattern()

        self.reset()

    def _generate_ground_pattern(self):
        """Generate dithered ground texture surface"""
        ground_height = NATIVE_HEIGHT - self.horizon
        pattern = pygame.Surface((NATIVE_WIDTH, ground_height))

        # Base colors (olive/yellow like C64)
        color1 = (160, 160, 80)  # Lighter olive
        color2 = (120, 120, 60)  # Darker olive

        # Create dithered pattern
        for y in range(ground_height):
            for x in range(NATIVE_WIDTH):
                # Checkerboard dither with some noise
                if (x + y) % 2 == 0:
                    color = color1 if random.random() > 0.3 else color2
                else:
                    color = color2 if random.random() > 0.3 else color1
                pattern.set_at((x, y), color)

        return pattern

    def _spawn_warriors(self):
        """Create warriors positioned across the field"""
        self.warriors = []
        # Warriors at different depths/rows
        for row in range(4):
            # Y position (further = higher on screen)
            base_y = self.horizon + 20 + row * 35
            # Number of warriors in this row
            num_in_row = 2 + row
            for i in range(num_in_row):
                # Spread across the width, avoiding center
                if num_in_row > 1:
                    x = 30 + (NATIVE_WIDTH - 60) * i / (num_in_row - 1)
                else:
                    x = NATIVE_WIDTH // 2
                # Skip center area where player runs
                if abs(x - NATIVE_WIDTH // 2) < 40:
                    continue
                warrior = {
                    'x': x,
                    'base_y': base_y,
                    'y': base_y,
                    'side': 'left' if x < NATIVE_WIDTH // 2 else 'right',
                    'throw_timer': random.uniform(0, 2.0),
                    'throwing': False,
                    'throw_frame': 0,
                    'scale': 0.6 + row * 0.15  # Further = smaller
                }
                self.warriors.append(warrior)

    def reset(self):
        """Reset level for new attempt"""
        self.progress = 0.0
        self.elapsed_time = 0.0
        self.spears.clear()
        self.spawn_timer = 1.0  # Brief delay before first spear
        self.player.is_jumping = False
        self.player.is_ducking = False
        self.player.action = PlayerAction.RUNNING
        self.player.make_invincible(1.5)
        self.ground_scroll = 0.0
        self._spawn_warriors()
        self.state_machine.set_level_state(LevelState.ACTIVE)

    def update(self, dt: float, input_handler: InputHandler):
        """Update level logic"""
        if self.state_machine.level_state != LevelState.ACTIVE:
            return

        # Update progress and music intensity
        self.update_progress(dt)

        # Update temple scale
        self.temple_scale = 0.3 + 0.7 * self.progress

        # Scroll ground and warriors to simulate running
        scroll_speed = 60 * self.speed_mult
        self.ground_scroll += scroll_speed * dt

        # Update warriors - move down screen to simulate running toward temple
        for warrior in self.warriors:
            warrior['y'] = warrior['base_y'] + (self.ground_scroll % 140)
            # Reset to top when off screen
            if warrior['y'] > NATIVE_HEIGHT + 20:
                warrior['y'] -= 140

        # Handle input
        if input_handler.was_pressed('up') and not self.player.is_jumping:
            self.player.jump(25.0, 0.35)
            self.sfx.play('jump')
        elif input_handler.is_held('down') and not self.player.is_jumping:
            self.player.duck()
        elif not input_handler.is_held('down'):
            self.player.stand()

        # Update player
        self.player.update(dt)

        # Spawn spears
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self._spawn_spear()
            # Spawn interval decreases as level progresses
            interval = self.base_spawn_interval * (1.0 - 0.5 * self.progress)
            self.spawn_timer = max(0.3, interval)

        # Update spears
        for spear in self.spears:
            spear.update(dt)

            # Check collision
            if spear.active and not self.player.invincible:
                if spear.collides_with_player(self.player):
                    self.player_hit()
                    return

        # Remove inactive spears
        self.spears = [s for s in self.spears if s.active]

        # Add score for surviving
        if int(self.elapsed_time) > int(self.elapsed_time - dt):
            self.add_score(10)

        # Check level complete
        if self.progress >= 1.0:
            self.level_complete()

    def _spawn_spear(self):
        """Spawn a new spear"""
        side = random.choice(['left', 'right'])
        height = random.choice(['high', 'low'])

        # Vary speed slightly for variety
        speed = self.spear_speed * random.uniform(0.9, 1.1)

        spear = Spear(side, height, speed, self.player.x)
        self.spears.append(spear)

    def render(self, surface: pygame.Surface):
        """Render the level"""
        # C64-style solid cyan sky
        pygame.draw.rect(surface, CYAN, (0, 0, NATIVE_WIDTH, self.horizon))

        # Temple in the distance (drawn on sky)
        self._draw_temple(surface)

        # Dithered ground
        self._draw_ground(surface)

        # Warriors on the field (drawn over ground)
        self._draw_warriors(surface)

        # Draw spears
        for spear in self.spears:
            self._draw_spear(surface, spear)

        # Draw player
        self._draw_player(surface)

        # HUD
        self.render_hud(surface)

        # Progress bar at bottom
        self._draw_progress_bar(surface)

    def _draw_temple(self, surface: pygame.Surface):
        """Draw stepped pyramid temple like C64 original"""
        scale = self.temple_scale
        center_x = NATIVE_WIDTH // 2

        # Stepped pyramid - multiple levels
        num_steps = 5
        total_height = int(50 * scale)
        base_width = int(100 * scale)
        step_height = total_height // num_steps

        # Draw each step from bottom to top
        for i in range(num_steps):
            # Each step is narrower than the one below
            step_width = base_width - (i * base_width // (num_steps + 1))
            step_y = self.horizon - (i + 1) * step_height

            # Main step body
            pygame.draw.rect(surface, BROWN,
                             (center_x - step_width // 2, step_y,
                              step_width, step_height))

            # Step line (horizontal detail)
            if step_width > 10:
                pygame.draw.line(surface, DARK_GREY,
                                 (center_x - step_width // 2 + 2, step_y + step_height - 1),
                                 (center_x + step_width // 2 - 2, step_y + step_height - 1))

        # Temple top structure
        if scale > 0.4:
            top_w = int(20 * scale)
            top_h = int(12 * scale)
            top_y = self.horizon - total_height - top_h
            pygame.draw.rect(surface, ORANGE,
                             (center_x - top_w // 2, top_y, top_w, top_h))

    def _draw_ground(self, surface: pygame.Surface):
        """Draw dithered ground texture like C64 original"""
        # Blit the pre-generated dithered pattern
        surface.blit(self.ground_pattern, (0, self.horizon))

    def _draw_warriors(self, surface: pygame.Surface):
        """Draw Aztec warriors on the field like C64 original"""
        # Sort by Y position so further warriors are drawn first
        sorted_warriors = sorted(self.warriors, key=lambda w: w['y'])

        for warrior in sorted_warriors:
            # Only draw if on screen
            if warrior['y'] < self.horizon or warrior['y'] > NATIVE_HEIGHT + 10:
                continue

            x = int(warrior['x'])
            y = int(warrior['y'])
            scale = warrior['scale']

            # Warrior dimensions
            body_w = int(6 * scale)
            body_h = int(10 * scale)
            head_size = int(4 * scale)

            # Skin color (brown)
            skin = (139, 90, 43)
            # Loincloth (white)
            cloth = WHITE

            # Head
            pygame.draw.rect(surface, skin,
                             (x - head_size // 2, y - body_h - head_size,
                              head_size, head_size))

            # Body/torso
            pygame.draw.rect(surface, skin,
                             (x - body_w // 2, y - body_h,
                              body_w, int(body_h * 0.6)))

            # Loincloth
            pygame.draw.rect(surface, cloth,
                             (x - body_w // 2, y - int(body_h * 0.4),
                              body_w, int(body_h * 0.4)))

            # Arms in throwing pose
            arm_len = int(5 * scale)
            if warrior['side'] == 'left':
                # Right arm extended (throwing toward player)
                pygame.draw.line(surface, skin,
                                 (x + body_w // 2, y - body_h + 2),
                                 (x + body_w // 2 + arm_len, y - body_h),
                                 max(1, int(2 * scale)))
            else:
                # Left arm extended
                pygame.draw.line(surface, skin,
                                 (x - body_w // 2, y - body_h + 2),
                                 (x - body_w // 2 - arm_len, y - body_h),
                                 max(1, int(2 * scale)))

            # Legs
            leg_spread = int(2 * scale)
            pygame.draw.line(surface, skin,
                             (x - leg_spread, y),
                             (x - leg_spread, y + int(3 * scale)),
                             max(1, int(2 * scale)))
            pygame.draw.line(surface, skin,
                             (x + leg_spread, y),
                             (x + leg_spread, y + int(3 * scale)),
                             max(1, int(2 * scale)))

    def _draw_spear(self, surface: pygame.Surface, spear: Spear):
        """Draw a spear"""
        x = int(spear.x)
        y = spear.get_screen_y(self.ground_y)

        # Spear dimensions
        length = 25
        thickness = 2

        # Spear color (wooden brown shaft)
        color = (180, 100, 40)

        # Draw spear shaft (horizontal)
        if spear.side == 'left':
            # Coming from left, tip points right
            shaft_start = x - length
            shaft_end = x
            pygame.draw.line(surface, color, (shaft_start, y), (shaft_end, y), thickness)
            # Spear tip (pointing right)
            pygame.draw.polygon(surface, GREY, [
                (shaft_end, y - 3),
                (shaft_end + 6, y),
                (shaft_end, y + 3)
            ])
        else:
            # Coming from right, tip points left
            shaft_start = x
            shaft_end = x + length
            pygame.draw.line(surface, color, (shaft_start, y), (shaft_end, y), thickness)
            # Spear tip (pointing left)
            pygame.draw.polygon(surface, GREY, [
                (shaft_start, y - 3),
                (shaft_start - 6, y),
                (shaft_start, y + 3)
            ])

        # Warning indicator when spear is approaching
        center_x = NATIVE_WIDTH // 2
        if not spear.passed_player:
            dist_to_player = abs(x - center_x)
            if dist_to_player < 80:
                # Show height indicator near player
                indicator_color = RED if spear.height == 'high' else YELLOW
                indicator_y = self.ground_y - 5 if spear.height == 'low' else self.ground_y - 25
                # Blink faster as spear approaches
                if dist_to_player < 40 or int(dist_to_player / 10) % 2 == 0:
                    pygame.draw.circle(surface, indicator_color, (center_x, indicator_y), 3)

    def _draw_player(self, surface: pygame.Surface):
        """Draw player figure like C64 original - viewed from behind"""
        x = self.player.x
        y = self.player.y

        # Flicker when invincible
        if self.player.invincible and int(self.player.invincible_timer * 10) % 2 == 0:
            return

        # Adjust Y for jumping/ducking
        if self.player.is_jumping:
            y -= int(self.player.jump_height)
        elif self.player.is_ducking:
            y += 8  # Lower position when ducking

        # Player dimensions
        body_w = 8
        body_h = 16 if not self.player.is_ducking else 10
        head_size = 6

        # Colors
        skin = (200, 150, 100)  # Lighter skin for player
        shirt = WHITE
        pants = BROWN

        if self.player.is_ducking:
            # Crouched position
            # Head (lower)
            pygame.draw.rect(surface, skin,
                             (x - head_size // 2, y - body_h - head_size + 4,
                              head_size, head_size))
            # Body (compressed)
            pygame.draw.rect(surface, shirt,
                             (x - body_w // 2, y - body_h,
                              body_w, body_h // 2))
            pygame.draw.rect(surface, pants,
                             (x - body_w // 2, y - body_h // 2,
                              body_w, body_h // 2))
        else:
            # Standing/running position
            # Head
            pygame.draw.rect(surface, skin,
                             (x - head_size // 2, y - body_h - head_size,
                              head_size, head_size))
            # Shirt (upper body)
            pygame.draw.rect(surface, shirt,
                             (x - body_w // 2, y - body_h,
                              body_w, body_h // 2))
            # Pants (lower body)
            pygame.draw.rect(surface, pants,
                             (x - body_w // 2, y - body_h // 2,
                              body_w, body_h // 2))

            # Running animation - alternating legs
            leg_offset = int(self.elapsed_time * 8) % 2
            if leg_offset == 0:
                pygame.draw.rect(surface, skin, (x - 3, y, 2, 4))
                pygame.draw.rect(surface, skin, (x + 1, y - 2, 2, 4))
            else:
                pygame.draw.rect(surface, skin, (x - 3, y - 2, 2, 4))
                pygame.draw.rect(surface, skin, (x + 1, y, 2, 4))

    def _draw_progress_bar(self, surface: pygame.Surface):
        """Draw progress bar at bottom"""
        bar_width = NATIVE_WIDTH - 20
        bar_height = 4
        bar_x = 10
        bar_y = NATIVE_HEIGHT - 8

        # Background
        pygame.draw.rect(surface, DARK_GREY, (bar_x, bar_y, bar_width, bar_height))

        # Progress fill
        fill_width = int(bar_width * self.progress)
        pygame.draw.rect(surface, GREEN, (bar_x, bar_y, fill_width, bar_height))

        # Border
        pygame.draw.rect(surface, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)
