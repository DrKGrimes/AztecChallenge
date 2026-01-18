"""
Base level class for Aztec Challenge
"""
import pygame
from abc import ABC, abstractmethod
from typing import Optional
from ..core.state_machine import StateMachine, LevelState
from ..core.input_handler import InputHandler
from ..audio.music_player import MusicPlayer
from ..audio.sound_effects import SoundEffects
from ..ui.hud import HUD
from ..constants import NATIVE_WIDTH, NATIVE_HEIGHT, PHASE_CONFIG


class BaseLevel(ABC):
    """Abstract base class for all levels"""

    # Override in subclasses
    LEVEL_NUMBER = 0
    LEVEL_NAME = "BASE LEVEL"

    def __init__(self, state_machine: StateMachine, music_player: MusicPlayer,
                 sound_effects: SoundEffects):
        self.state_machine = state_machine
        self.music = music_player
        self.sfx = sound_effects
        self.hud = HUD()

        # Level state
        self.progress = 0.0  # 0.0 to 1.0
        self.elapsed_time = 0.0
        self.level_duration = 60.0  # Default, override in subclasses

        # Difficulty multipliers from phase
        phase = state_machine.player_state.phase
        self.speed_mult = PHASE_CONFIG[phase]['speed']
        self.duration_mult = PHASE_CONFIG[phase]['duration']
        self.spawn_mult = PHASE_CONFIG[phase]['spawn_rate']

        # Apply duration multiplier
        self.level_duration *= self.duration_mult

    @abstractmethod
    def reset(self):
        """Reset the level for a new attempt"""
        pass

    @abstractmethod
    def update(self, dt: float, input_handler: InputHandler):
        """Update level logic"""
        pass

    @abstractmethod
    def render(self, surface: pygame.Surface):
        """Render the level"""
        pass

    def update_progress(self, dt: float):
        """Update level progress and music intensity"""
        self.elapsed_time += dt
        self.progress = min(1.0, self.elapsed_time / self.level_duration)
        self.music.set_intensity(self.progress)

    def render_hud(self, surface: pygame.Surface):
        """Render the HUD"""
        ps = self.state_machine.player_state
        self.hud.render(
            surface,
            lives=ps.lives,
            score=ps.score,
            level=ps.level,
            phase=ps.phase,
            high_score=ps.high_score
        )

    def player_hit(self):
        """Called when player is hit"""
        self.sfx.play('death')
        game_over = self.state_machine.player_died()
        if not game_over:
            self.reset()

    def level_complete(self):
        """Called when level is completed"""
        self.sfx.play('complete')
        self.state_machine.level_complete()

    def add_score(self, points: int):
        """Add points to score"""
        self.state_machine.player_state.add_score(points)
