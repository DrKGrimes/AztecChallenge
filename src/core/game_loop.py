"""
Main game loop for Aztec Challenge
"""
import pygame
from typing import Callable, Optional


class GameLoop:
    """Manages the main game loop with fixed timestep"""

    def __init__(self, target_fps: int = 60):
        self.target_fps = target_fps
        self.target_dt = 1.0 / target_fps
        self.clock = pygame.time.Clock()
        self.running = False
        self.accumulator = 0.0
        self.frame_time = 0.0
        self.fps = 0.0
        self._fps_update_time = 0.0
        self._frame_count = 0

    def start(self, update_fn: Callable[[float], None],
              render_fn: Callable[[float], None],
              event_fn: Optional[Callable[[pygame.event.Event], None]] = None):
        """
        Start the game loop.

        Args:
            update_fn: Called with delta time for game logic
            render_fn: Called with interpolation factor for rendering
            event_fn: Called for each pygame event
        """
        self.running = True

        while self.running:
            # Calculate delta time
            self.frame_time = self.clock.tick(self.target_fps) / 1000.0

            # Cap frame time to prevent spiral of death
            if self.frame_time > 0.25:
                self.frame_time = 0.25

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event_fn:
                    event_fn(event)

            # Fixed timestep accumulator
            self.accumulator += self.frame_time

            # Update game logic at fixed rate
            while self.accumulator >= self.target_dt:
                update_fn(self.target_dt)
                self.accumulator -= self.target_dt

            # Calculate interpolation for smooth rendering
            alpha = self.accumulator / self.target_dt

            # Render
            render_fn(alpha)

            # Update FPS counter
            self._update_fps()

    def _update_fps(self):
        """Update FPS counter"""
        self._frame_count += 1
        self._fps_update_time += self.frame_time

        if self._fps_update_time >= 1.0:
            self.fps = self._frame_count / self._fps_update_time
            self._frame_count = 0
            self._fps_update_time = 0.0

    def stop(self):
        """Stop the game loop"""
        self.running = False
