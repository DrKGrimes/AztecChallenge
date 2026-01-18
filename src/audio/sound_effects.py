"""
Sound effects for Aztec Challenge
"""
import pygame
import numpy as np
from typing import Dict
from .sid_synth import SIDSynth
from ..constants import SAMPLE_RATE


class SoundEffects:
    """Manages game sound effects"""

    def __init__(self):
        self.synth = SIDSynth()
        self._sounds: Dict[str, pygame.mixer.Sound] = {}
        self._channel: pygame.mixer.Channel = None
        self._generate_effects()

    def _generate_effects(self):
        """Pre-generate all sound effects"""
        # Jump sound - rising pitch
        self._sounds['jump'] = self._create_jump_sound()

        # Death sound - falling pitch with noise
        self._sounds['death'] = self._create_death_sound()

        # Hit/damage sound
        self._sounds['hit'] = self._create_hit_sound()

        # Level complete fanfare
        self._sounds['complete'] = self._create_complete_sound()

        # Menu select
        self._sounds['select'] = self._create_select_sound()

        # Dive splash (for piranha level)
        self._sounds['splash'] = self._create_splash_sound()

    def _create_jump_sound(self) -> pygame.mixer.Sound:
        """Create a rising pitch jump sound"""
        duration = 0.15
        num_samples = int(SAMPLE_RATE * duration)
        t = np.linspace(0, duration, num_samples, endpoint=False)

        # Rising frequency from 200 to 600 Hz
        freq = 200 + 400 * (t / duration)
        wave = np.sin(2 * np.pi * freq * t)

        # Quick attack, sustain, release envelope
        envelope = np.ones(num_samples)
        release_start = int(0.8 * num_samples)
        envelope[release_start:] = np.linspace(1, 0, num_samples - release_start)

        wave = (wave * envelope * 0.3 * 32767).astype(np.int16)
        return pygame.mixer.Sound(buffer=wave.tobytes())

    def _create_death_sound(self) -> pygame.mixer.Sound:
        """Create a falling pitch death sound"""
        duration = 0.5
        num_samples = int(SAMPLE_RATE * duration)
        t = np.linspace(0, duration, num_samples, endpoint=False)

        # Falling frequency from 400 to 50 Hz
        freq = 400 - 350 * (t / duration)
        wave = np.sin(2 * np.pi * freq * t)

        # Add some noise
        noise = np.random.uniform(-0.3, 0.3, num_samples)
        wave = wave * 0.7 + noise * 0.3

        # Envelope
        envelope = np.linspace(1, 0, num_samples)

        wave = (wave * envelope * 0.4 * 32767).astype(np.int16)
        return pygame.mixer.Sound(buffer=wave.tobytes())

    def _create_hit_sound(self) -> pygame.mixer.Sound:
        """Create a short hit/damage sound"""
        duration = 0.1
        num_samples = int(SAMPLE_RATE * duration)

        # White noise burst
        wave = np.random.uniform(-1, 1, num_samples)

        # Quick decay
        envelope = np.exp(-10 * np.linspace(0, 1, num_samples))

        wave = (wave * envelope * 0.35 * 32767).astype(np.int16)
        return pygame.mixer.Sound(buffer=wave.tobytes())

    def _create_complete_sound(self) -> pygame.mixer.Sound:
        """Create a level complete fanfare"""
        duration = 0.8
        num_samples = int(SAMPLE_RATE * duration)
        t = np.linspace(0, duration, num_samples, endpoint=False)

        # Three ascending notes: A, C, E
        wave = np.zeros(num_samples)
        note_samples = num_samples // 3

        # A4 (440 Hz)
        t1 = t[:note_samples]
        wave[:note_samples] = np.sin(2 * np.pi * 440 * t1)

        # C5 (523 Hz)
        t2 = t[:note_samples]
        wave[note_samples:2*note_samples] = np.sin(2 * np.pi * 523 * t2)

        # E5 (659 Hz) - longer
        t3 = t[:note_samples]
        wave[2*note_samples:] = np.sin(2 * np.pi * 659 * t3)

        # Envelope for each note
        envelope = np.zeros(num_samples)
        for i in range(3):
            start = i * note_samples
            end = start + note_samples if i < 2 else num_samples
            length = end - start
            envelope[start:end] = np.concatenate([
                np.linspace(0, 1, int(length * 0.1)),
                np.ones(int(length * 0.6)),
                np.linspace(1, 0, length - int(length * 0.7))
            ])[:length]

        wave = (wave * envelope * 0.3 * 32767).astype(np.int16)
        return pygame.mixer.Sound(buffer=wave.tobytes())

    def _create_select_sound(self) -> pygame.mixer.Sound:
        """Create a menu selection sound"""
        duration = 0.08
        num_samples = int(SAMPLE_RATE * duration)
        t = np.linspace(0, duration, num_samples, endpoint=False)

        # Short beep at 880 Hz
        wave = np.sin(2 * np.pi * 880 * t)

        # Quick envelope
        envelope = np.exp(-20 * np.linspace(0, 1, num_samples))

        wave = (wave * envelope * 0.25 * 32767).astype(np.int16)
        return pygame.mixer.Sound(buffer=wave.tobytes())

    def _create_splash_sound(self) -> pygame.mixer.Sound:
        """Create a water splash sound"""
        duration = 0.2
        num_samples = int(SAMPLE_RATE * duration)

        # Filtered noise
        wave = np.random.uniform(-1, 1, num_samples)

        # Simple low-pass filter effect
        for i in range(1, num_samples):
            wave[i] = wave[i] * 0.3 + wave[i-1] * 0.7

        # Envelope
        envelope = np.exp(-8 * np.linspace(0, 1, num_samples))

        wave = (wave * envelope * 0.3 * 32767).astype(np.int16)
        return pygame.mixer.Sound(buffer=wave.tobytes())

    def play(self, sound_name: str):
        """Play a sound effect"""
        if sound_name in self._sounds:
            # Use a dedicated channel for sound effects
            if self._channel is None:
                pygame.mixer.set_num_channels(8)
                self._channel = pygame.mixer.Channel(3)
            self._channel.play(self._sounds[sound_name])

    def play_on_channel(self, sound_name: str, channel: int):
        """Play a sound effect on a specific channel"""
        if sound_name in self._sounds:
            pygame.mixer.Channel(channel).play(self._sounds[sound_name])
