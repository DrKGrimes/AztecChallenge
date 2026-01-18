"""
Level 4: The Vermin
Auto-scrolling corridor where player dodges scorpions and snakes.
Side-scrolling view with high and low jumps.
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
    DARK_GREY, RED, YELLOW, GREEN, PURPLE
)


class Vermin:
    """A scorpion or snake enemy"""

    def __init__(self, x: float, vermin_type: str, speed: float):
        self.x = x
        self.type = vermin_type  # 'scorpion' or 'snake'
        self.speed = speed
        self.active = True
        self.animation_frame = 0
        self.animation_timer = 0.0

        # Hitbox based on type
        if self.type == 'scorpion':
            self.width = 16
            self.height = 12
            self.y_offset = 0  # Ground level
        else:  # snake
            self.width = 20
            self.height = 6
            self.y_offset = 6  # Lower to ground

    def update(self, dt: float, scroll_speed: float):
        """Update vermin position"""
        self.x -= scroll_speed * dt

        # Animation
        self.animation_timer += dt
        if self.animation_timer >= 0.1:
            self.animation_timer = 0.0
            self.animation_frame = (self.animation_frame + 1) % 4

        if self.x < -30:
            self.active = False

    def get_hitbox(self, ground_y: int) -> pygame.Rect:
        """Get collision rectangle"""
        y = ground_y - self.height - self.y_offset
        return pygame.Rect(self.x, y, self.width, self.height)


class Level4Vermin(BaseLevel):
    """Level 4: The Vermin - Dodge scorpions and snakes"""

    LEVEL_NUMBER = 4
    LEVEL_NAME = "THE VERMIN"

    def __init__(self, state_machine: StateMachine, music_player: MusicPlayer,
                 sound_effects: SoundEffects):
        super().__init__(state_machine, music_player, sound_effects)

        self.level_duration = 80.0 * self.duration_mult  # ~80 seconds to survive

        # Player setup
        self.player_x = 60
        self.ground_y = NATIVE_HEIGHT - 30
        self.player = Player(self.player_x, self.ground_y)

        # Jumping
        self.is_jumping = False
        self.jump_type = None  # 'low' or 'high'
        self.jump_height = 0.0
        self.jump_timer = 0.0
        self.jump_duration = 0.4

        # Vermin
        self.vermin: List[Vermin] = []
        self.spawn_timer = 0.0
        self.base_spawn_interval = 1.2 / self.spawn_mult
        self.scroll_speed = 100 * self.speed_mult

        # Background scrolling
        self.bg_offset = 0.0

        self.reset()

    def reset(self):
        """Reset level for new attempt"""
        self.progress = 0.0
        self.elapsed_time = 0.0
        self.vermin.clear()
        self.spawn_timer = 1.0
        self.is_jumping = False
        self.jump_type = None
        self.jump_height = 0.0
        self.jump_timer = 0.0
        self.player.make_invincible(1.5)
        self.state_machine.set_level_state(LevelState.ACTIVE)

    def update(self, dt: float, input_handler: InputHandler):
        """Update level logic"""
        if self.state_machine.level_state != LevelState.ACTIVE:
            return

        # Update progress
        self.update_progress(dt)

        # Background scrolling
        self.bg_offset = (self.bg_offset + self.scroll_speed * dt) % 40

        # Handle jump input
        if not self.is_jumping:
            if input_handler.was_pressed('up'):
                self._start_jump('high')
                self.sfx.play('jump')
            elif input_handler.was_pressed('down'):
                self._start_jump('low')
                self.sfx.play('jump')

        # Update jump
        if self.is_jumping:
            self.jump_timer += dt
            t = self.jump_timer / self.jump_duration

            if t < 1.0:
                # Parabolic arc
                max_height = 35 if self.jump_type == 'high' else 18
                self.jump_height = max_height * (1 - (2 * t - 1) ** 2)
            else:
                self.is_jumping = False
                self.jump_height = 0.0
                self.jump_timer = 0.0
                self.jump_type = None

        # Update player animation
        self.player.update(dt)

        # Spawn vermin
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self._spawn_vermin()
            interval = self.base_spawn_interval * (1.0 - 0.3 * self.progress)
            self.spawn_timer = max(0.4, interval)

        # Update vermin and check collisions
        for vermin in self.vermin:
            vermin.update(dt, self.scroll_speed)

            if vermin.active and not self.player.invincible:
                if self._check_collision(vermin):
                    self.player_hit()
                    return

        # Remove inactive vermin
        self.vermin = [v for v in self.vermin if v.active]

        # Score for surviving
        if int(self.elapsed_time) > int(self.elapsed_time - dt):
            self.add_score(15)

        # Check level complete
        if self.progress >= 1.0:
            self.level_complete()

    def _start_jump(self, jump_type: str):
        """Start a jump"""
        self.is_jumping = True
        self.jump_type = jump_type
        self.jump_timer = 0.0

    def _spawn_vermin(self):
        """Spawn a new vermin"""
        # Choose type - scorpions need high jump, snakes need low jump
        vermin_type = random.choice(['scorpion', 'snake'])

        # Speed increases with progress
        speed = self.scroll_speed * (1.0 + 0.3 * self.progress)

        vermin = Vermin(NATIVE_WIDTH + 20, vermin_type, speed)
        self.vermin.append(vermin)

    def _check_collision(self, vermin: Vermin) -> bool:
        """Check if player collides with vermin"""
        # Player hitbox
        player_y = self.ground_y - self.jump_height
        player_rect = pygame.Rect(self.player_x - 8, player_y - 20, 16, 20)

        # Vermin hitbox
        vermin_rect = vermin.get_hitbox(self.ground_y)

        if not player_rect.colliderect(vermin_rect):
            return False

        # Check if player jumped correctly
        if vermin.type == 'scorpion':
            # Need high jump to clear scorpion
            if self.jump_type == 'high' and self.jump_height > 20:
                return False
        else:  # snake
            # Low jump clears snake (or high jump)
            if self.is_jumping and self.jump_height > 10:
                return False

        return True

    def render(self, surface: pygame.Surface):
        """Render the level"""
        # Background - dark corridor
        surface.fill((30, 25, 20))

        # Floor
        self._draw_floor(surface)

        # Walls
        self._draw_walls(surface)

        # Draw vermin
        for vermin in self.vermin:
            self._draw_vermin(surface, vermin)

        # Draw player
        self._draw_player(surface)

        # HUD
        self.render_hud(surface)

        # Timer
        remaining = max(0, self.level_duration - self.elapsed_time)
        from ..ui.pixel_font import PixelFont
        font = PixelFont(scale=1)
        font.render_centered(surface, f"TIME: {int(remaining)}", NATIVE_HEIGHT - 10, YELLOW)

    def _draw_floor(self, surface: pygame.Surface):
        """Draw the scrolling floor"""
        floor_y = self.ground_y

        # Floor tiles
        pygame.draw.rect(surface, BROWN, (0, floor_y, NATIVE_WIDTH, NATIVE_HEIGHT - floor_y))

        # Scrolling lines
        for i in range(10):
            x = int((i * 40 - self.bg_offset) % (NATIVE_WIDTH + 40) - 40)
            pygame.draw.line(surface, DARK_GREY, (x, floor_y), (x + 20, floor_y + 15), 2)

    def _draw_walls(self, surface: pygame.Surface):
        """Draw corridor walls"""
        # Top wall
        pygame.draw.rect(surface, (50, 40, 35), (0, 0, NATIVE_WIDTH, 40))

        # Torch/decoration pattern
        for i in range(8):
            x = int((i * 50 - self.bg_offset * 0.5) % (NATIVE_WIDTH + 50) - 25)
            # Torch holder
            pygame.draw.rect(surface, GREY, (x, 25, 6, 15))
            # Flame
            pygame.draw.ellipse(surface, ORANGE, (x - 2, 15, 10, 12))
            pygame.draw.ellipse(surface, YELLOW, (x, 18, 6, 8))

    def _draw_vermin(self, surface: pygame.Surface, vermin: Vermin):
        """Draw a vermin creature"""
        x = int(vermin.x)
        y = self.ground_y - vermin.y_offset

        if vermin.type == 'scorpion':
            self._draw_scorpion(surface, x, y, vermin.animation_frame)
        else:
            self._draw_snake(surface, x, y, vermin.animation_frame)

    def _draw_scorpion(self, surface: pygame.Surface, x: int, y: int, frame: int):
        """Draw a scorpion"""
        # Body
        pygame.draw.ellipse(surface, (80, 40, 20), (x, y - 10, 14, 8))

        # Tail (animated)
        tail_offset = [0, -2, -4, -2][frame]
        pygame.draw.arc(surface, (80, 40, 20),
                        (x + 8, y - 18 + tail_offset, 10, 16), 0, 3.14, 2)
        # Stinger
        pygame.draw.circle(surface, RED, (x + 13, y - 16 + tail_offset), 2)

        # Claws
        pygame.draw.ellipse(surface, (80, 40, 20), (x - 4, y - 8, 6, 4))
        pygame.draw.ellipse(surface, (80, 40, 20), (x - 6, y - 10, 6, 4))

        # Legs
        for i in range(3):
            leg_y = y - 2 - i * 2
            pygame.draw.line(surface, (60, 30, 15), (x + 2 + i * 3, y - 6), (x + i * 3, leg_y))
            pygame.draw.line(surface, (60, 30, 15), (x + 12 - i * 3, y - 6), (x + 14 - i * 3, leg_y))

    def _draw_snake(self, surface: pygame.Surface, x: int, y: int, frame: int):
        """Draw a snake"""
        # Body segments with wave animation
        wave = [0, 1, 2, 1, 0, -1, -2, -1]
        offset = frame

        for i in range(6):
            seg_x = x + i * 4
            seg_y = y - 4 + wave[(i + offset) % 8]
            color = GREEN if i % 2 == 0 else (0, 100, 0)
            pygame.draw.ellipse(surface, color, (seg_x, seg_y, 6, 4))

        # Head
        pygame.draw.ellipse(surface, GREEN, (x - 4, y - 5, 6, 5))
        # Eyes
        pygame.draw.circle(surface, RED, (x - 2, y - 4), 1)
        # Tongue
        if frame % 2 == 0:
            pygame.draw.line(surface, RED, (x - 4, y - 3), (x - 8, y - 3))
            pygame.draw.line(surface, RED, (x - 8, y - 3), (x - 10, y - 5))
            pygame.draw.line(surface, RED, (x - 8, y - 3), (x - 10, y - 1))

    def _draw_player(self, surface: pygame.Surface):
        """Draw the player"""
        x = int(self.player_x)
        y = int(self.ground_y - self.jump_height)

        # Flicker if invincible
        if self.player.invincible and int(self.player.invincible_timer * 10) % 2 == 0:
            return

        # Running/jumping animation
        frame = int(self.elapsed_time * 10) % 4

        if self.is_jumping:
            # Jumping pose
            # Body
            pygame.draw.rect(surface, ORANGE, (x - 4, y - 16, 8, 10))
            # Head
            pygame.draw.ellipse(surface, (200, 150, 120), (x - 3, y - 22, 6, 6))
            # Arms up
            pygame.draw.rect(surface, (200, 150, 120), (x - 7, y - 20, 3, 6))
            pygame.draw.rect(surface, (200, 150, 120), (x + 4, y - 20, 3, 6))
            # Legs tucked
            pygame.draw.rect(surface, BROWN, (x - 3, y - 6, 3, 5))
            pygame.draw.rect(surface, BROWN, (x + 1, y - 6, 3, 5))
        else:
            # Running animation
            # Body
            pygame.draw.rect(surface, ORANGE, (x - 4, y - 16, 8, 10))
            # Head
            pygame.draw.ellipse(surface, (200, 150, 120), (x - 3, y - 22, 6, 6))
            # Arms swinging
            arm_offset = [-2, 0, 2, 0][frame]
            pygame.draw.rect(surface, (200, 150, 120), (x - 7 + arm_offset, y - 14, 3, 6))
            pygame.draw.rect(surface, (200, 150, 120), (x + 4 - arm_offset, y - 14, 3, 6))
            # Legs
            leg_offset = [0, 3, 0, -3][frame]
            pygame.draw.rect(surface, BROWN, (x - 3, y - 6, 3, 6 + leg_offset))
            pygame.draw.rect(surface, BROWN, (x + 1, y - 6, 3, 6 - leg_offset))
