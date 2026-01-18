"""
Player entity for Aztec Challenge
"""
import pygame
from enum import Enum, auto
from typing import Tuple, Optional
from ..constants import (
    NATIVE_WIDTH, NATIVE_HEIGHT, WHITE, RED, YELLOW, ORANGE, BROWN,
    LIGHT_RED, CYAN
)


class PlayerAction(Enum):
    """Player actions"""
    IDLE = auto()
    RUNNING = auto()
    JUMPING = auto()
    DUCKING = auto()
    SWIMMING = auto()
    DIVING = auto()
    DYING = auto()


class Player:
    """Player character with various states and animations"""

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.base_y = y  # Ground level
        self.action = PlayerAction.RUNNING
        self.facing_right = True

        # Physics
        self.velocity_y = 0.0
        self.velocity_x = 0.0

        # Animation
        self.animation_frame = 0
        self.animation_timer = 0.0
        self.animation_speed = 0.1  # Seconds per frame

        # Jump/duck state
        self.is_jumping = False
        self.is_ducking = False
        self.jump_height = 0.0
        self.jump_timer = 0.0

        # Invincibility (after respawn)
        self.invincible = False
        self.invincible_timer = 0.0

        # Size (varies by action)
        self.width = 12
        self.height = 20

    def update(self, dt: float):
        """Update player state"""
        # Update animation
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0.0
            self.animation_frame = (self.animation_frame + 1) % 4

        # Update invincibility
        if self.invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.invincible = False

        # Update jump
        if self.is_jumping:
            self.jump_timer += dt
            # Parabolic jump arc
            jump_duration = 0.4
            if self.jump_timer < jump_duration:
                # Sinusoidal jump curve for smooth arc
                progress = self.jump_timer / jump_duration
                self.jump_height = self.jump_height * (1 - (2 * progress - 1) ** 2)
                if progress > 0.5:
                    self.jump_height = self.jump_height * (1 - (2 * progress - 1) ** 2)
            else:
                self.is_jumping = False
                self.jump_height = 0.0
                self.jump_timer = 0.0
                if self.action == PlayerAction.JUMPING:
                    self.action = PlayerAction.RUNNING

    def jump(self, height: float = 30.0, duration: float = 0.4):
        """Start a jump"""
        if not self.is_jumping and not self.is_ducking:
            self.is_jumping = True
            self.jump_timer = 0.0
            self.jump_height = height
            self._max_jump_height = height
            self.action = PlayerAction.JUMPING

    def duck(self):
        """Start ducking"""
        if not self.is_jumping:
            self.is_ducking = True
            self.action = PlayerAction.DUCKING
            self.height = 10  # Shorter hitbox when ducking

    def stand(self):
        """Stop ducking"""
        self.is_ducking = False
        self.height = 20
        if self.action == PlayerAction.DUCKING:
            self.action = PlayerAction.RUNNING

    def make_invincible(self, duration: float = 2.0):
        """Make player temporarily invincible"""
        self.invincible = True
        self.invincible_timer = duration

    def get_hitbox(self) -> pygame.Rect:
        """Get the player's collision rectangle"""
        y_offset = self.jump_height if self.is_jumping else 0
        if self.is_ducking:
            return pygame.Rect(self.x - 6, self.y - 10 - y_offset, 12, 10)
        return pygame.Rect(self.x - 6, self.y - 20 - y_offset, 12, 20)

    def draw(self, surface: pygame.Surface, view: str = 'back'):
        """Draw the player"""
        if self.invincible and int(self.invincible_timer * 10) % 2 == 0:
            return  # Flicker when invincible

        y_offset = self.jump_height if self.is_jumping else 0

        if view == 'back':
            self._draw_back_view(surface, y_offset)
        elif view == 'side':
            self._draw_side_view(surface, y_offset)
        elif view == 'top':
            self._draw_top_view(surface, y_offset)

    def _draw_back_view(self, surface: pygame.Surface, y_offset: float):
        """Draw player from behind (Level 1 - Gauntlet)"""
        x = int(self.x)
        y = int(self.y - y_offset)

        if self.is_ducking:
            # Ducking sprite - compact
            # Body
            pygame.draw.rect(surface, ORANGE, (x - 5, y - 8, 10, 8))
            # Head
            pygame.draw.rect(surface, LIGHT_RED, (x - 3, y - 12, 6, 4))
        elif self.is_jumping:
            # Jumping sprite - arms up
            # Body
            pygame.draw.rect(surface, ORANGE, (x - 4, y - 18, 8, 12))
            # Head
            pygame.draw.rect(surface, LIGHT_RED, (x - 3, y - 22, 6, 4))
            # Arms up
            pygame.draw.rect(surface, LIGHT_RED, (x - 6, y - 20, 2, 6))
            pygame.draw.rect(surface, LIGHT_RED, (x + 4, y - 20, 2, 6))
            # Legs tucked
            pygame.draw.rect(surface, BROWN, (x - 3, y - 6, 2, 4))
            pygame.draw.rect(surface, BROWN, (x + 1, y - 6, 2, 4))
        else:
            # Running animation
            frame = self.animation_frame
            # Body
            pygame.draw.rect(surface, ORANGE, (x - 4, y - 18, 8, 12))
            # Head
            pygame.draw.rect(surface, LIGHT_RED, (x - 3, y - 22, 6, 4))
            # Arms swinging
            arm_offset = [-2, 0, 2, 0][frame]
            pygame.draw.rect(surface, LIGHT_RED, (x - 6 + arm_offset, y - 16, 2, 6))
            pygame.draw.rect(surface, LIGHT_RED, (x + 4 - arm_offset, y - 16, 2, 6))
            # Legs running
            leg_offset = [0, 2, 0, -2][frame]
            pygame.draw.rect(surface, BROWN, (x - 3, y - 6, 2, 6 + leg_offset))
            pygame.draw.rect(surface, BROWN, (x + 1, y - 6, 2, 6 - leg_offset))

    def _draw_side_view(self, surface: pygame.Surface, y_offset: float):
        """Draw player from the side (Levels 2, 4, 7)"""
        x = int(self.x)
        y = int(self.y - y_offset)
        flip = -1 if not self.facing_right else 1

        if self.is_jumping:
            # Jumping sprite
            # Body
            pygame.draw.rect(surface, ORANGE, (x - 4, y - 16, 8, 10))
            # Head
            pygame.draw.ellipse(surface, LIGHT_RED, (x - 3, y - 22, 6, 6))
            # Legs tucked
            pygame.draw.rect(surface, BROWN, (x - 2, y - 6, 4, 4))
        else:
            # Running animation
            frame = self.animation_frame
            # Body
            pygame.draw.rect(surface, ORANGE, (x - 4, y - 16, 8, 10))
            # Head
            pygame.draw.ellipse(surface, LIGHT_RED, (x - 3, y - 22, 6, 6))
            # Legs animation
            if frame % 2 == 0:
                pygame.draw.rect(surface, BROWN, (x - 2, y - 6, 3, 6))
                pygame.draw.rect(surface, BROWN, (x + 1, y - 4, 3, 4))
            else:
                pygame.draw.rect(surface, BROWN, (x - 2, y - 4, 3, 4))
                pygame.draw.rect(surface, BROWN, (x + 1, y - 6, 3, 6))

    def _draw_top_view(self, surface: pygame.Surface, y_offset: float):
        """Draw player from above (Level 5 - Piranhas)"""
        x = int(self.x)
        y = int(self.y)

        # Swimming sprite - oval body
        pygame.draw.ellipse(surface, ORANGE, (x - 6, y - 10, 12, 20))
        # Head
        pygame.draw.ellipse(surface, LIGHT_RED, (x - 4, y - 14, 8, 8))

        # Arms swimming animation
        frame = self.animation_frame
        arm_spread = [4, 6, 4, 2][frame]
        pygame.draw.rect(surface, LIGHT_RED, (x - 8, y - 4, 4, 2))
        pygame.draw.rect(surface, LIGHT_RED, (x + 4, y - 4, 4, 2))
