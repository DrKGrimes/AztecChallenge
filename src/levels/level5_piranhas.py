"""
Level 5: The Piranhas
Top-down swimming level where player must reach the top of the screen
multiple times while avoiding piranhas. Can dive briefly to avoid them.
"""
import pygame
import random
import math
from typing import List
from .base_level import BaseLevel
from ..entities.player import Player, PlayerAction
from ..core.input_handler import InputHandler
from ..core.state_machine import StateMachine, LevelState
from ..audio.music_player import MusicPlayer
from ..audio.sound_effects import SoundEffects
from ..constants import (
    NATIVE_WIDTH, NATIVE_HEIGHT, BLACK, WHITE, BLUE, CYAN, DARK_GREY,
    RED, YELLOW, GREEN, ORANGE, LIGHT_BLUE
)


class Piranha:
    """A piranha enemy"""

    def __init__(self, x: float, y: float, behavior: str):
        self.x = x
        self.y = y
        self.behavior = behavior  # 'chase', 'patrol', 'random'
        self.speed = 40.0
        self.direction = random.uniform(0, 2 * math.pi)
        self.animation_frame = 0
        self.animation_timer = 0.0

        # Patrol behavior
        self.patrol_center_x = x
        self.patrol_center_y = y
        self.patrol_angle = random.uniform(0, 2 * math.pi)

    def update(self, dt: float, player_x: float, player_y: float, player_diving: bool):
        """Update piranha position"""
        self.animation_timer += dt
        if self.animation_timer >= 0.1:
            self.animation_timer = 0.0
            self.animation_frame = (self.animation_frame + 1) % 4

        if self.behavior == 'chase' and not player_diving:
            # Move toward player
            dx = player_x - self.x
            dy = player_y - self.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist > 5:
                self.x += (dx / dist) * self.speed * dt
                self.y += (dy / dist) * self.speed * dt
                self.direction = math.atan2(dy, dx)

        elif self.behavior == 'patrol':
            # Circle around patrol center
            self.patrol_angle += dt * 1.5
            target_x = self.patrol_center_x + math.cos(self.patrol_angle) * 40
            target_y = self.patrol_center_y + math.sin(self.patrol_angle) * 30

            dx = target_x - self.x
            dy = target_y - self.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist > 2:
                self.x += (dx / dist) * self.speed * dt
                self.y += (dy / dist) * self.speed * dt
                self.direction = math.atan2(dy, dx)

        else:  # random
            # Random direction changes
            if random.random() < dt * 2:
                self.direction += random.uniform(-1, 1)

            self.x += math.cos(self.direction) * self.speed * dt
            self.y += math.sin(self.direction) * self.speed * dt

        # Keep in bounds
        margin = 10
        if self.x < margin:
            self.x = margin
            self.direction = random.uniform(-0.5, 0.5)
        elif self.x > NATIVE_WIDTH - margin:
            self.x = NATIVE_WIDTH - margin
            self.direction = random.uniform(2.6, 3.7)
        if self.y < 30:
            self.y = 30
            self.direction = random.uniform(0.5, 2.6)
        elif self.y > NATIVE_HEIGHT - margin:
            self.y = NATIVE_HEIGHT - margin
            self.direction = random.uniform(-2.6, -0.5)

    def collides_with(self, px: float, py: float, radius: float = 10) -> bool:
        """Check collision with player"""
        dx = self.x - px
        dy = self.y - py
        return (dx * dx + dy * dy) < (radius + 8) ** 2


class Level5Piranhas(BaseLevel):
    """Level 5: The Piranhas - Swim and avoid deadly fish"""

    LEVEL_NUMBER = 5
    LEVEL_NAME = "THE PIRANHAS"

    def __init__(self, state_machine: StateMachine, music_player: MusicPlayer,
                 sound_effects: SoundEffects):
        super().__init__(state_machine, music_player, sound_effects)

        self.level_duration = 90.0 * self.duration_mult

        # Player setup
        self.player_x = NATIVE_WIDTH // 2
        self.player_y = NATIVE_HEIGHT - 50
        self.player = Player(self.player_x, self.player_y)
        self.player_speed = 60.0

        # Diving mechanic
        self.is_diving = False
        self.dive_timer = 0.0
        self.max_dive_time = 1.0
        self.dive_cooldown = 0.0
        self.dive_cooldown_max = 0.5

        # Level progress
        self.crossings_needed = 17
        self.crossings_done = 0
        self.at_top = False

        # Piranhas
        self.piranhas: List[Piranha] = []
        self._spawn_initial_piranhas()

        # Water effect
        self.water_offset = 0.0

        self.reset()

    def _spawn_initial_piranhas(self):
        """Spawn the initial set of piranhas"""
        self.piranhas.clear()

        num_piranhas = 4 + self.state_machine.player_state.phase

        for i in range(num_piranhas):
            x = random.uniform(30, NATIVE_WIDTH - 30)
            y = random.uniform(50, NATIVE_HEIGHT - 50)
            behavior = random.choice(['chase', 'patrol', 'random'])
            self.piranhas.append(Piranha(x, y, behavior))

    def reset(self):
        """Reset level for new attempt"""
        self.progress = 0.0
        self.elapsed_time = 0.0
        self.player_x = NATIVE_WIDTH // 2
        self.player_y = NATIVE_HEIGHT - 50
        self.is_diving = False
        self.dive_timer = 0.0
        self.dive_cooldown = 0.0
        self.crossings_done = 0
        self.at_top = False
        self._spawn_initial_piranhas()
        self.player.make_invincible(1.5)
        self.state_machine.set_level_state(LevelState.ACTIVE)

    def update(self, dt: float, input_handler: InputHandler):
        """Update level logic"""
        if self.state_machine.level_state != LevelState.ACTIVE:
            return

        self.elapsed_time += dt
        self.progress = min(1.0, self.crossings_done / self.crossings_needed)
        self.music.set_intensity(self.progress)

        # Water animation
        self.water_offset = (self.water_offset + dt * 20) % 20

        # Handle diving
        self.dive_cooldown -= dt
        if input_handler.is_held('action') and not self.is_diving and self.dive_cooldown <= 0:
            self.is_diving = True
            self.dive_timer = 0.0
            self.sfx.play('splash')

        if self.is_diving:
            self.dive_timer += dt
            if self.dive_timer >= self.max_dive_time or not input_handler.is_held('action'):
                self.is_diving = False
                self.dive_cooldown = self.dive_cooldown_max

        # Handle movement (slower while diving)
        speed = self.player_speed * (0.5 if self.is_diving else 1.0)

        if input_handler.is_held('up'):
            self.player_y -= speed * dt
        if input_handler.is_held('down'):
            self.player_y += speed * dt
        if input_handler.is_held('left'):
            self.player_x -= speed * dt
        if input_handler.is_held('right'):
            self.player_x += speed * dt

        # Keep player in bounds
        self.player_x = max(15, min(NATIVE_WIDTH - 15, self.player_x))
        self.player_y = max(25, min(NATIVE_HEIGHT - 15, self.player_y))

        # Check for reaching top
        if self.player_y <= 30 and not self.at_top:
            self.at_top = True
            self.crossings_done += 1
            self.add_score(50)

            if self.crossings_done >= self.crossings_needed:
                self.level_complete()
                return

            # Add a new piranha on crossing
            if random.random() < 0.5:
                x = random.uniform(30, NATIVE_WIDTH - 30)
                y = random.uniform(80, NATIVE_HEIGHT - 50)
                behavior = random.choice(['chase', 'patrol', 'random'])
                self.piranhas.append(Piranha(x, y, behavior))

        elif self.player_y > 50:
            self.at_top = False

        # Update piranhas
        for piranha in self.piranhas:
            piranha.update(dt, self.player_x, self.player_y, self.is_diving)

            # Check collision (not while diving or invincible)
            if not self.is_diving and not self.player.invincible:
                if piranha.collides_with(self.player_x, self.player_y):
                    self.player_hit()
                    return

        # Update player
        self.player.update(dt)

    def render(self, surface: pygame.Surface):
        """Render the level"""
        # Water background
        self._draw_water(surface)

        # Draw safe zone at top
        pygame.draw.rect(surface, (0, 80, 60), (0, 0, NATIVE_WIDTH, 25))
        pygame.draw.line(surface, GREEN, (0, 25), (NATIVE_WIDTH, 25), 2)

        # Draw piranhas
        for piranha in self.piranhas:
            self._draw_piranha(surface, piranha)

        # Draw player
        self._draw_player(surface)

        # Dive indicator
        self._draw_dive_meter(surface)

        # HUD
        self.render_hud(surface)

        # Crossings counter
        from ..ui.pixel_font import PixelFont
        font = PixelFont(scale=1)
        font.render_centered(surface,
                             f"CROSSINGS: {self.crossings_done}/{self.crossings_needed}",
                             NATIVE_HEIGHT - 12, YELLOW)

    def _draw_water(self, surface: pygame.Surface):
        """Draw animated water background"""
        # Base water color
        surface.fill((20, 60, 100))

        # Wave pattern
        for y in range(0, NATIVE_HEIGHT, 10):
            offset = math.sin((y + self.water_offset) * 0.2) * 3
            wave_color = (30, 70, 120) if y % 20 == 0 else (25, 65, 110)
            for x in range(0, NATIVE_WIDTH, 20):
                pygame.draw.ellipse(surface, wave_color,
                                    (x + offset, y, 25, 8))

    def _draw_piranha(self, surface: pygame.Surface, piranha: Piranha):
        """Draw a piranha"""
        x = int(piranha.x)
        y = int(piranha.y)
        frame = piranha.animation_frame

        # Determine facing direction
        facing_right = math.cos(piranha.direction) > 0

        # Body
        body_color = (180, 80, 80)
        pygame.draw.ellipse(surface, body_color, (x - 8, y - 5, 16, 10))

        # Tail
        tail_offset = [-2, 0, 2, 0][frame]
        if facing_right:
            pygame.draw.polygon(surface, body_color, [
                (x - 8, y),
                (x - 14 + tail_offset, y - 4),
                (x - 14 + tail_offset, y + 4)
            ])
        else:
            pygame.draw.polygon(surface, body_color, [
                (x + 8, y),
                (x + 14 - tail_offset, y - 4),
                (x + 14 - tail_offset, y + 4)
            ])

        # Fin
        pygame.draw.polygon(surface, (150, 60, 60), [
            (x, y - 5),
            (x - 2, y - 10),
            (x + 2, y - 10)
        ])

        # Eye
        eye_x = x + 4 if facing_right else x - 4
        pygame.draw.circle(surface, WHITE, (eye_x, y - 2), 2)
        pygame.draw.circle(surface, BLACK, (eye_x, y - 2), 1)

        # Teeth
        teeth_x = x + 7 if facing_right else x - 7
        pygame.draw.rect(surface, WHITE, (teeth_x, y - 1, 2, 2))
        pygame.draw.rect(surface, WHITE, (teeth_x, y + 1, 2, 2))

    def _draw_player(self, surface: pygame.Surface):
        """Draw the swimming player"""
        x = int(self.player_x)
        y = int(self.player_y)

        # Flicker if invincible
        if self.player.invincible and int(self.player.invincible_timer * 10) % 2 == 0:
            return

        if self.is_diving:
            # Underwater - darker, smaller
            # Shadow/depth effect
            pygame.draw.ellipse(surface, (10, 40, 70), (x - 5, y - 4, 10, 8))
            # Bubbles
            for i in range(3):
                bx = x + random.randint(-8, 8)
                by = y - 10 - i * 5
                pygame.draw.circle(surface, (100, 150, 200), (bx, by), 2)
        else:
            # Swimming on surface
            # Body (top-down view)
            pygame.draw.ellipse(surface, ORANGE, (x - 6, y - 10, 12, 20))

            # Head
            pygame.draw.ellipse(surface, (200, 150, 120), (x - 4, y - 14, 8, 8))

            # Arms swimming animation
            frame = int(self.elapsed_time * 8) % 4
            arm_spread = [6, 8, 6, 4][frame]
            pygame.draw.rect(surface, (200, 150, 120), (x - arm_spread - 3, y - 4, 4, 2))
            pygame.draw.rect(surface, (200, 150, 120), (x + arm_spread - 1, y - 4, 4, 2))

            # Ripple effect
            pygame.draw.ellipse(surface, (80, 120, 160), (x - 10, y - 3, 20, 6), 1)

    def _draw_dive_meter(self, surface: pygame.Surface):
        """Draw dive stamina meter"""
        meter_width = 40
        meter_height = 6
        meter_x = 10
        meter_y = NATIVE_HEIGHT - 20

        # Background
        pygame.draw.rect(surface, DARK_GREY, (meter_x, meter_y, meter_width, meter_height))

        # Fill (based on dive time or cooldown)
        if self.is_diving:
            fill = 1.0 - (self.dive_timer / self.max_dive_time)
            color = CYAN
        elif self.dive_cooldown > 0:
            fill = 1.0 - (self.dive_cooldown / self.dive_cooldown_max)
            color = YELLOW
        else:
            fill = 1.0
            color = GREEN

        fill_width = int(meter_width * fill)
        pygame.draw.rect(surface, color, (meter_x, meter_y, fill_width, meter_height))

        # Border
        pygame.draw.rect(surface, WHITE, (meter_x, meter_y, meter_width, meter_height), 1)

        # Label
        from ..ui.pixel_font import PixelFont
        font = PixelFont(scale=1)
        font.render_at(surface, "DIVE", meter_x, meter_y - 10, WHITE)
