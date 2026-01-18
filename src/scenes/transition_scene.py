"""
Level transition scene for Aztec Challenge
"""
import pygame
from ..ui.pixel_font import PixelFont
from ..ui.hud import HUD
from ..constants import (
    NATIVE_WIDTH, NATIVE_HEIGHT, BLACK, WHITE, YELLOW, CYAN,
    LEVEL_NAMES
)


class TransitionScene:
    """Displays level name before starting"""

    def __init__(self):
        self.font = PixelFont(scale=1)
        self.large_font = PixelFont(scale=2)
        self.hud = HUD()
        self.display_time = 0.0
        self.duration = 3.0  # Show for 3 seconds

    def reset(self):
        """Reset transition timer"""
        self.display_time = 0.0

    def update(self, dt: float, input_handler) -> bool:
        """Update transition. Returns True when ready to start level."""
        self.display_time += dt

        # Skip with action button
        if input_handler.was_pressed('action') and self.display_time > 0.5:
            return True

        return self.display_time >= self.duration

    def render(self, surface: pygame.Surface, level: int, phase: int):
        """Render the transition screen"""
        self.hud.render_level_intro(surface, level, phase)
