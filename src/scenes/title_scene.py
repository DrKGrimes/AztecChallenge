"""
Title screen scene for Aztec Challenge
"""
import pygame
import math
from ..ui.pixel_font import PixelFont
from ..constants import (
    NATIVE_WIDTH, NATIVE_HEIGHT, BLACK, WHITE, YELLOW, CYAN, RED,
    ORANGE, GREEN, BROWN, DARK_GREY
)


class TitleScene:
    """Title screen with main menu"""

    LEVEL_NAMES = [
        "THE GAUNTLET",
        "THE STAIRS",
        "THE TEMPLE",
        "THE VERMIN",
        "THE PIRANHAS",
        "FLOOR TRAPS",
        "THE BRIDGE"
    ]

    def __init__(self):
        self.font = PixelFont(scale=1)
        self.large_font = PixelFont(scale=2)
        self.menu_index = 0
        self.menu_items = ["START GAME", "LEVEL SELECT", "CONTROLS", "QUIT"]
        self.showing_controls = False
        self.showing_level_select = False
        self.selected_level = 0  # 0-6 for levels 1-7
        self.animation_time = 0.0

    def update(self, dt: float, input_handler) -> str:
        """Update title screen. Returns action string or 'start:N' for level N."""
        self.animation_time += dt

        if self.showing_controls:
            if input_handler.any_key_pressed:
                self.showing_controls = False
            return "none"

        if self.showing_level_select:
            # Level select navigation
            if input_handler.was_pressed('up'):
                self.selected_level = (self.selected_level - 1) % 7
            elif input_handler.was_pressed('down'):
                self.selected_level = (self.selected_level + 1) % 7
            elif input_handler.was_pressed('action'):
                # Return start command with level number
                return f"start:{self.selected_level + 1}"
            elif input_handler.was_pressed('pause'):
                # ESC to go back
                self.showing_level_select = False
            return "none"

        # Menu navigation
        if input_handler.was_pressed('up'):
            self.menu_index = (self.menu_index - 1) % len(self.menu_items)
        elif input_handler.was_pressed('down'):
            self.menu_index = (self.menu_index + 1) % len(self.menu_items)
        elif input_handler.was_pressed('action'):
            selected = self.menu_items[self.menu_index]
            if selected == "START GAME":
                return "start:1"
            elif selected == "LEVEL SELECT":
                self.showing_level_select = True
            elif selected == "CONTROLS":
                self.showing_controls = True
            elif selected == "QUIT":
                return "quit"

        return "none"

    def render(self, surface: pygame.Surface):
        """Render the title screen"""
        # Background
        surface.fill((10, 5, 15))

        # Animated background pattern (temple silhouette)
        self._draw_background(surface)

        if self.showing_controls:
            self._draw_controls(surface)
        elif self.showing_level_select:
            self._draw_level_select(surface)
        else:
            self._draw_title(surface)
            self._draw_menu(surface)

    def _draw_background(self, surface: pygame.Surface):
        """Draw animated temple background"""
        # Starfield
        for i in range(50):
            x = (i * 47 + int(self.animation_time * 5)) % NATIVE_WIDTH
            y = (i * 31) % (NATIVE_HEIGHT - 60)
            brightness = 50 + (i * 7) % 100
            pygame.draw.circle(surface, (brightness, brightness, brightness), (x, y), 1)

        # Temple silhouette at bottom
        center_x = NATIVE_WIDTH // 2
        base_y = NATIVE_HEIGHT - 30

        # Pyramid
        points = [
            (center_x - 80, base_y),
            (center_x + 80, base_y),
            (center_x + 50, base_y - 40),
            (center_x - 50, base_y - 40),
        ]
        pygame.draw.polygon(surface, (30, 20, 35), points)

        # Temple top
        pygame.draw.rect(surface, (40, 25, 45),
                         (center_x - 30, base_y - 60, 60, 20))

        # Door glow
        glow = int(30 + 20 * math.sin(self.animation_time * 2))
        pygame.draw.rect(surface, (glow, glow // 2, 0),
                         (center_x - 8, base_y - 50, 16, 20))

    def _draw_title(self, surface: pygame.Surface):
        """Draw the game title"""
        # Title text with shadow
        title = "AZTEC"
        title2 = "CHALLENGE"

        # Shadow
        self.large_font.render_centered(surface, title, 32, DARK_GREY)
        self.large_font.render_centered(surface, title2, 52, DARK_GREY)

        # Main title with color animation
        hue_offset = int(self.animation_time * 50) % 360
        # Cycle between yellow and orange
        color = YELLOW if int(self.animation_time * 2) % 2 == 0 else ORANGE

        self.large_font.render_centered(surface, title, 30, color)
        self.large_font.render_centered(surface, title2, 50, color)

        # Subtitle
        self.font.render_centered(surface, "A CLASSIC REMAKE", 75, CYAN)

    def _draw_menu(self, surface: pygame.Surface):
        """Draw the menu options"""
        start_y = 100

        for i, item in enumerate(self.menu_items):
            y = start_y + i * 18

            if i == self.menu_index:
                # Selected item
                color = YELLOW
                # Blinking cursor
                if int(self.animation_time * 4) % 2 == 0:
                    cursor_x = (NATIVE_WIDTH - len(item) * 8) // 2 - 12
                    pygame.draw.polygon(surface, YELLOW, [
                        (cursor_x, y + 4),
                        (cursor_x + 6, y + 8),
                        (cursor_x, y + 12)
                    ])
            else:
                color = WHITE

            self.font.render_centered(surface, item, y, color)

        # Instructions
        self.font.render_centered(surface, "USE ARROWS TO SELECT",
                                  NATIVE_HEIGHT - 25, DARK_GREY)
        self.font.render_centered(surface, "PRESS SPACE TO CONFIRM",
                                  NATIVE_HEIGHT - 15, DARK_GREY)

    def _draw_controls(self, surface: pygame.Surface):
        """Draw controls help screen"""
        self.font.render_centered(surface, "CONTROLS", 10, CYAN)

        controls = [
            ("L1 GAUNTLET", "UP=JUMP DOWN=DUCK"),
            ("L2 STAIRS", "LEFT/RIGHT DODGE"),
            ("L3 TEMPLE", "ARROWS TO MOVE"),
            ("L4 VERMIN", "UP=HIGH DOWN=LOW"),
            ("L5 PIRANHAS", "ARROWS SPACE=DIVE"),
            ("L6 TRAPS", "ARROWS TO MOVE"),
            ("L7 BRIDGE", "UP=HI LEFT=MED DOWN=LO"),
        ]

        y = 28
        for label, keys in controls:
            self.font.render_at(surface, label, 8, y, YELLOW)
            self.font.render_at(surface, keys, 100, y, WHITE)
            y += 18

        # General controls
        self.font.render_at(surface, "GENERAL:", 8, y + 5, CYAN)
        self.font.render_at(surface, "P=PAUSE  ESC=QUIT", 100, y + 5, WHITE)

        self.font.render_centered(surface, "PRESS ANY KEY",
                                  NATIVE_HEIGHT - 12, CYAN)

    def _draw_level_select(self, surface: pygame.Surface):
        """Draw level selection screen"""
        self.font.render_centered(surface, "SELECT LEVEL", 10, CYAN)

        start_y = 35
        for i, name in enumerate(self.LEVEL_NAMES):
            y = start_y + i * 20

            if i == self.selected_level:
                # Selected level
                color = YELLOW
                # Blinking cursor
                if int(self.animation_time * 4) % 2 == 0:
                    cursor_x = 20
                    pygame.draw.polygon(surface, YELLOW, [
                        (cursor_x, y + 4),
                        (cursor_x + 6, y + 8),
                        (cursor_x, y + 12)
                    ])
            else:
                color = WHITE

            # Level number and name
            self.font.render_at(surface, f"LEVEL {i + 1}:", 30, y, color)
            self.font.render_at(surface, name, 120, y, color)

        # Instructions
        self.font.render_centered(surface, "SPACE TO START",
                                  NATIVE_HEIGHT - 25, DARK_GREY)
        self.font.render_centered(surface, "ESC TO GO BACK",
                                  NATIVE_HEIGHT - 12, DARK_GREY)
