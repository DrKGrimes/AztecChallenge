"""
Main game controller for Aztec Challenge
"""
import pygame
import os
import json
from typing import Optional

from .constants import (
    NATIVE_WIDTH, NATIVE_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BLACK
)
from .core.state_machine import StateMachine, GameState, LevelState
from .core.input_handler import InputHandler
from .core.game_loop import GameLoop
from .audio.music_player import MusicPlayer
from .audio.sound_effects import SoundEffects
from .scenes.title_scene import TitleScene
from .scenes.transition_scene import TransitionScene
from .scenes.game_scene import GameScene
from .scenes.game_over_scene import GameOverScene


class Game:
    """Main game class that orchestrates all components"""

    def __init__(self):
        # Initialize Pygame
        pygame.init()
        pygame.display.set_caption("Aztec Challenge")

        # Create display
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.native_surface = pygame.Surface((NATIVE_WIDTH, NATIVE_HEIGHT))

        # Core systems
        self.state_machine = StateMachine()
        self.input_handler = InputHandler()
        self.game_loop = GameLoop(FPS)

        # Audio
        self.music = MusicPlayer()
        self.sfx = SoundEffects()

        # Scenes
        self.title_scene = TitleScene()
        self.transition_scene = TransitionScene()
        self.game_scene = GameScene(self.state_machine, self.music, self.sfx)
        self.game_over_scene = GameOverScene()

        # Load high score
        self._load_high_score()

        # Start title music
        self.music.play_title_music()

    def _load_high_score(self):
        """Load high score from file"""
        save_path = os.path.expanduser("~/.aztec_challenge_save.json")
        try:
            if os.path.exists(save_path):
                with open(save_path, 'r') as f:
                    data = json.load(f)
                    self.state_machine.player_state.high_score = data.get('high_score', 0)
        except Exception:
            pass

    def _save_high_score(self):
        """Save high score to file"""
        save_path = os.path.expanduser("~/.aztec_challenge_save.json")
        try:
            data = {'high_score': self.state_machine.player_state.high_score}
            with open(save_path, 'w') as f:
                json.dump(data, f)
        except Exception:
            pass

    def run(self):
        """Start the game"""
        self.game_loop.start(
            update_fn=self._update,
            render_fn=self._render,
            event_fn=self._handle_event
        )

        # Cleanup
        self._save_high_score()
        pygame.quit()

    def _handle_event(self, event: pygame.event.Event):
        """Handle pygame events"""
        self.input_handler.handle_event(event)

    def _update(self, dt: float):
        """Update game logic"""
        self.input_handler.update()
        self.state_machine.update(dt)

        # Update music
        if self.state_machine.state == GameState.PLAYING:
            self.music.update(dt)

        # State-specific updates
        state = self.state_machine.state

        if state == GameState.TITLE:
            action = self.title_scene.update(dt, self.input_handler)
            if action.startswith("start:"):
                # Parse level number from action string
                level = int(action.split(":")[1])
                self._start_new_game(level)
            elif action == "quit":
                self.game_loop.stop()

        elif state == GameState.TRANSITION:
            ready = self.transition_scene.update(dt, self.input_handler)
            if ready:
                self.state_machine.set_state(GameState.PLAYING)
                self.state_machine.set_level_state(LevelState.ACTIVE)
                self.music.start()

        elif state == GameState.PLAYING:
            self.game_scene.update(dt, self.input_handler)

            # Check for pause
            if self.input_handler.was_pressed('pause'):
                self.state_machine.set_state(GameState.PAUSED)
                self.music.stop()

            # Check if level state changed
            if self.state_machine.state == GameState.TRANSITION:
                # Level complete, load next level
                self.transition_scene.reset()
                self.game_scene.load_level(self.state_machine.player_state.level)

            elif self.state_machine.state == GameState.GAME_OVER:
                self.music.stop()
                self.game_over_scene.reset(victory=False)
                self._save_high_score()

            elif self.state_machine.state == GameState.VICTORY:
                self.music.stop()
                self.game_over_scene.reset(victory=True)
                self._save_high_score()

        elif state == GameState.PAUSED:
            if self.input_handler.was_pressed('pause'):
                self.state_machine.set_state(GameState.PLAYING)
                self.music.start()

        elif state == GameState.GAME_OVER or state == GameState.VICTORY:
            if self.game_over_scene.update(dt, self.input_handler):
                self.state_machine.set_state(GameState.TITLE)
                self.music.play_title_music()

    def _render(self, alpha: float):
        """Render the game"""
        # Clear native surface
        self.native_surface.fill(BLACK)

        # Render current state
        state = self.state_machine.state

        if state == GameState.TITLE:
            self.title_scene.render(self.native_surface)

        elif state == GameState.TRANSITION:
            ps = self.state_machine.player_state
            self.transition_scene.render(self.native_surface, ps.level, ps.phase)

        elif state == GameState.PLAYING:
            self.game_scene.render(self.native_surface)

        elif state == GameState.PAUSED:
            # Render game behind pause overlay
            self.game_scene.render(self.native_surface)
            self._render_pause_overlay()

        elif state == GameState.GAME_OVER or state == GameState.VICTORY:
            ps = self.state_machine.player_state
            self.game_over_scene.render(self.native_surface, ps.score, ps.high_score)

        # Scale native surface to screen
        scaled = pygame.transform.scale(self.native_surface,
                                         (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(scaled, (0, 0))
        pygame.display.flip()

    def _render_pause_overlay(self):
        """Render pause screen overlay"""
        # Semi-transparent overlay
        overlay = pygame.Surface((NATIVE_WIDTH, NATIVE_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.native_surface.blit(overlay, (0, 0))

        # Pause text
        from .ui.pixel_font import PixelFont
        font = PixelFont(scale=2)
        font.render_centered(self.native_surface, "PAUSED", 80, (255, 255, 255))

        small_font = PixelFont(scale=1)
        small_font.render_centered(self.native_surface, "PRESS P TO RESUME", 110,
                                   (200, 200, 200))

    def _start_new_game(self, start_level: int = 1):
        """Start a new game from specified level"""
        # Stop title music
        self.music.stop()

        # Preserve high score
        high_score = self.state_machine.player_state.high_score

        # Reset state
        self.state_machine.start_game()
        self.state_machine.player_state.high_score = high_score
        self.state_machine.player_state.level = start_level

        # Load selected level
        self.game_scene.load_level(start_level)
        self.transition_scene.reset()

        # Play select sound
        self.sfx.play('select')
