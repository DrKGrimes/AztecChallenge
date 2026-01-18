"""
Heads-up display for Aztec Challenge
"""
import pygame
from typing import Optional
from .pixel_font import PixelFont
from ..constants import (
    NATIVE_WIDTH, NATIVE_HEIGHT, WHITE, YELLOW, RED, CYAN,
    LEVEL_NAMES
)


class HUD:
    """Renders the game HUD with lives, score, and level info"""

    def __init__(self):
        self.font = PixelFont(scale=1)
        self.large_font = PixelFont(scale=2)

    def render(self, surface: pygame.Surface, lives: int, score: int,
               level: int, phase: int, high_score: Optional[int] = None):
        """Render the HUD on the given surface"""
        # Lives on the left
        lives_text = f"LIVES:{lives}"
        self.font.render_at(surface, lives_text, 4, 4, RED if lives <= 1 else WHITE)

        # Score in the center
        score_text = f"SCORE:{score:06d}"
        score_surf = self.font.render(score_text, YELLOW)
        x = (NATIVE_WIDTH - score_surf.get_width()) // 2
        surface.blit(score_surf, (x, 4))

        # Level/Phase on the right
        level_text = f"P{phase}-L{level}"
        text_width = len(level_text) * 8
        self.font.render_at(surface, level_text, NATIVE_WIDTH - text_width - 4, 4, CYAN)

        # High score (if provided)
        if high_score is not None:
            hi_text = f"HI:{high_score:06d}"
            hi_width = len(hi_text) * 8
            self.font.render_at(surface, hi_text, NATIVE_WIDTH - hi_width - 4, 14, WHITE)

    def render_level_intro(self, surface: pygame.Surface, level: int, phase: int):
        """Render the level introduction screen"""
        # Dark background
        surface.fill((0, 0, 20))

        # Phase info
        phase_text = f"PHASE {phase}"
        self.font.render_centered(surface, phase_text, 60, CYAN)

        # Level number
        level_num_text = f"LEVEL {level}"
        self.large_font.render_centered(surface, level_num_text, 80, WHITE)

        # Level name
        level_name = LEVEL_NAMES.get(level, "UNKNOWN")
        self.large_font.render_centered(surface, level_name, 110, YELLOW)

        # Ready prompt
        self.font.render_centered(surface, "GET READY!", 160, WHITE)

    def render_game_over(self, surface: pygame.Surface, score: int, high_score: int):
        """Render the game over screen"""
        surface.fill((20, 0, 0))

        self.large_font.render_centered(surface, "GAME OVER", 60, RED)

        score_text = f"SCORE: {score:06d}"
        self.font.render_centered(surface, score_text, 110, WHITE)

        hi_text = f"HIGH SCORE: {high_score:06d}"
        self.font.render_centered(surface, hi_text, 130, YELLOW)

        self.font.render_centered(surface, "PRESS SPACE TO CONTINUE", 170, WHITE)

    def render_victory(self, surface: pygame.Surface, score: int):
        """Render the victory screen"""
        surface.fill((0, 20, 0))

        self.large_font.render_centered(surface, "VICTORY!", 50, YELLOW)

        self.font.render_centered(surface, "YOU HAVE COMPLETED", 90, WHITE)
        self.font.render_centered(surface, "ALL FOUR PHASES!", 105, WHITE)

        score_text = f"FINAL SCORE: {score:06d}"
        self.font.render_centered(surface, score_text, 140, CYAN)

        self.font.render_centered(surface, "PRESS SPACE TO PLAY AGAIN", 170, WHITE)
