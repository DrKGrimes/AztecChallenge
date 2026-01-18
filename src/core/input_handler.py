"""
Input handling for Aztec Challenge
"""
import pygame
from dataclasses import dataclass


@dataclass
class InputState:
    """Current state of all inputs"""
    up: bool = False
    down: bool = False
    left: bool = False
    right: bool = False
    action: bool = False
    pause: bool = False

    def reset(self):
        """Reset all inputs to False"""
        self.up = False
        self.down = False
        self.left = False
        self.right = False
        self.action = False
        self.pause = False


class InputHandler:
    """Handles keyboard and gamepad input"""

    # Key mappings
    KEY_UP = [pygame.K_UP, pygame.K_w]
    KEY_DOWN = [pygame.K_DOWN, pygame.K_s]
    KEY_LEFT = [pygame.K_LEFT, pygame.K_a]
    KEY_RIGHT = [pygame.K_RIGHT, pygame.K_d]
    KEY_ACTION = [pygame.K_SPACE, pygame.K_RETURN, pygame.K_z]
    KEY_PAUSE = [pygame.K_p, pygame.K_ESCAPE]

    def __init__(self):
        self.current = InputState()
        self.previous = InputState()
        self._keys_pressed = set()
        self._keys_released = set()
        self._any_key_this_frame = False

    def update(self):
        """Update input states - call at start of each frame"""
        # Store previous state
        self.previous = InputState(
            up=self.current.up,
            down=self.current.down,
            left=self.current.left,
            right=self.current.right,
            action=self.current.action,
            pause=self.current.pause
        )

        # Get current keyboard state
        keys = pygame.key.get_pressed()

        self.current.up = any(keys[k] for k in self.KEY_UP)
        self.current.down = any(keys[k] for k in self.KEY_DOWN)
        self.current.left = any(keys[k] for k in self.KEY_LEFT)
        self.current.right = any(keys[k] for k in self.KEY_RIGHT)
        self.current.action = any(keys[k] for k in self.KEY_ACTION)
        self.current.pause = any(keys[k] for k in self.KEY_PAUSE)

        # Store whether any key was pressed this frame (before clearing)
        self._any_key_this_frame = len(self._keys_pressed) > 0

        # Clear per-frame events for next frame
        self._keys_pressed.clear()
        self._keys_released.clear()

    def handle_event(self, event: pygame.event.Event):
        """Handle pygame events for press/release detection"""
        if event.type == pygame.KEYDOWN:
            self._keys_pressed.add(event.key)
        elif event.type == pygame.KEYUP:
            self._keys_released.add(event.key)

    def was_pressed(self, input_name: str) -> bool:
        """Check if input was just pressed this frame"""
        current = getattr(self.current, input_name, False)
        previous = getattr(self.previous, input_name, False)
        return current and not previous

    def was_released(self, input_name: str) -> bool:
        """Check if input was just released this frame"""
        current = getattr(self.current, input_name, False)
        previous = getattr(self.previous, input_name, False)
        return not current and previous

    def is_held(self, input_name: str) -> bool:
        """Check if input is currently held"""
        return getattr(self.current, input_name, False)

    @property
    def any_key_pressed(self) -> bool:
        """Check if any key was pressed this frame"""
        return self._any_key_this_frame
