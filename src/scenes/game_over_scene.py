"""
Game over and victory scenes for Aztec Challenge
"""
import pygame
from ..ui.pixel_font import PixelFont
from ..ui.hud import HUD
from ..constants import (
    NATIVE_WIDTH, NATIVE_HEIGHT, BLACK, WHITE, YELLOW, RED, GREEN, CYAN
)


class GameOverScene:
    """Handles both game over and victory screens"""

    def __init__(self):
        self.font = PixelFont(scale=1)
        self.large_font = PixelFont(scale=2)
        self.hud = HUD()
        self.display_time = 0.0
        self.is_victory = False

    def reset(self, victory: bool = False):
        """Reset the scene"""
        self.display_time = 0.0
        self.is_victory = victory

    def update(self, dt: float, input_handler) -> bool:
        """Update scene. Returns True when ready to return to title."""
        self.display_time += dt

        # Need to wait a moment before accepting input
        if self.display_time > 1.0 and input_handler.was_pressed('action'):
            return True

        return False

    def render(self, surface: pygame.Surface, score: int, high_score: int):
        """Render the game over or victory screen"""
        if self.is_victory:
            self.hud.render_victory(surface, score)
        else:
            self.hud.render_game_over(surface, score, high_score)
