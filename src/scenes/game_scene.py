"""
Main game scene that manages level gameplay
"""
import pygame
from typing import Optional
from ..core.state_machine import StateMachine, GameState, LevelState
from ..core.input_handler import InputHandler
from ..audio.music_player import MusicPlayer
from ..audio.sound_effects import SoundEffects
from ..levels.base_level import BaseLevel
from ..levels.level1_gauntlet import Level1Gauntlet
from ..levels.level2_stairs import Level2Stairs
from ..levels.level3_temple import Level3Temple
from ..levels.level4_vermin import Level4Vermin
from ..levels.level5_piranhas import Level5Piranhas
from ..levels.level6_floor_traps import Level6FloorTraps
from ..levels.level7_bridge import Level7Bridge


LEVEL_CLASSES = [
    Level1Gauntlet,
    Level2Stairs,
    Level3Temple,
    Level4Vermin,
    Level5Piranhas,
    Level6FloorTraps,
    Level7Bridge,
]


class GameScene:
    """Manages active gameplay across all levels"""

    def __init__(self, state_machine: StateMachine, music_player: MusicPlayer,
                 sound_effects: SoundEffects):
        self.state_machine = state_machine
        self.music = music_player
        self.sfx = sound_effects
        self.current_level: Optional[BaseLevel] = None

    def load_level(self, level_num: int):
        """Load a specific level (1-7)"""
        if 1 <= level_num <= 7:
            level_class = LEVEL_CLASSES[level_num - 1]
            self.current_level = level_class(self.state_machine, self.music, self.sfx)
            self.current_level.reset()

    def update(self, dt: float, input_handler: InputHandler):
        """Update the current level"""
        if self.current_level:
            self.current_level.update(dt, input_handler)

    def render(self, surface: pygame.Surface):
        """Render the current level"""
        if self.current_level:
            self.current_level.render(surface)
