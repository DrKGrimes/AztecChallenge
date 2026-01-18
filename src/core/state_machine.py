"""
Game state machine for Aztec Challenge
"""
from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Optional


class GameState(Enum):
    """Main game states"""
    TITLE = auto()
    TRANSITION = auto()
    PLAYING = auto()
    DYING = auto()
    GAME_OVER = auto()
    VICTORY = auto()
    PAUSED = auto()


class LevelState(Enum):
    """States within a level"""
    INTRO = auto()
    ACTIVE = auto()
    DYING = auto()
    RESPAWNING = auto()
    COMPLETE = auto()


@dataclass
class PlayerState:
    """Player progress state"""
    phase: int = 1
    level: int = 1
    lives: int = 5
    score: int = 0
    high_score: int = 0

    def lose_life(self) -> bool:
        """Lose a life. Returns True if game over."""
        self.lives -= 1
        return self.lives <= 0

    def reset_lives(self):
        """Reset lives for new level attempt"""
        self.lives = 5

    def advance_level(self) -> bool:
        """Advance to next level. Returns True if phase complete."""
        if self.level >= 7:
            self.level = 1
            if self.phase >= 4:
                return True  # Game complete!
            self.phase += 1
        else:
            self.level += 1
        self.lives = 5
        return False

    def add_score(self, points: int):
        """Add points to score"""
        self.score += points
        if self.score > self.high_score:
            self.high_score = self.score


class StateMachine:
    """Manages game state transitions"""

    def __init__(self):
        self.state = GameState.TITLE
        self.level_state = LevelState.INTRO
        self.player_state = PlayerState()
        self._state_time = 0.0
        self._level_state_time = 0.0

    @property
    def state_time(self) -> float:
        """Time spent in current state"""
        return self._state_time

    @property
    def level_state_time(self) -> float:
        """Time spent in current level state"""
        return self._level_state_time

    def update(self, dt: float):
        """Update state timers"""
        self._state_time += dt
        self._level_state_time += dt

    def set_state(self, new_state: GameState):
        """Transition to a new game state"""
        if new_state != self.state:
            self.state = new_state
            self._state_time = 0.0

    def set_level_state(self, new_state: LevelState):
        """Transition to a new level state"""
        if new_state != self.level_state:
            self.level_state = new_state
            self._level_state_time = 0.0

    def start_game(self):
        """Start a new game"""
        self.player_state = PlayerState()
        self.player_state.high_score = self.player_state.high_score  # Preserve high score
        self.set_state(GameState.TRANSITION)
        self.set_level_state(LevelState.INTRO)

    def player_died(self) -> bool:
        """Handle player death. Returns True if game over."""
        game_over = self.player_state.lose_life()
        if game_over:
            self.set_state(GameState.GAME_OVER)
        else:
            self.set_level_state(LevelState.RESPAWNING)
        return game_over

    def level_complete(self) -> bool:
        """Handle level completion. Returns True if game complete."""
        self.player_state.add_score(1000 * self.player_state.phase)
        game_complete = self.player_state.advance_level()
        if game_complete:
            self.set_state(GameState.VICTORY)
        else:
            self.set_state(GameState.TRANSITION)
            self.set_level_state(LevelState.INTRO)
        return game_complete

    def get_difficulty_multiplier(self, stat: str) -> float:
        """Get difficulty multiplier for current phase"""
        from ..constants import PHASE_CONFIG
        return PHASE_CONFIG[self.player_state.phase].get(stat, 1.0)
