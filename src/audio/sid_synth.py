"""
SID-style synthesizer for Aztec Challenge
Generates C64-like waveforms using numpy
"""
import numpy as np
import pygame
from typing import Optional, Dict
from ..constants import SAMPLE_RATE


class SIDSynth:
    """Synthesizes SID chip-style waveforms"""

    def __init__(self, sample_rate: int = SAMPLE_RATE):
        self.sample_rate = sample_rate
        pygame.mixer.init(frequency=sample_rate, size=-16, channels=1, buffer=512)
        self._sound_cache: Dict[str, pygame.mixer.Sound] = {}

    def generate_pulse(self, frequency: float, duration: float,
                       duty_cycle: float = 0.5, volume: float = 0.3) -> np.ndarray:
        """Generate a pulse wave (square wave with variable duty cycle)"""
        num_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, num_samples, endpoint=False)
        wave = np.where((t * frequency) % 1.0 < duty_cycle, 1.0, -1.0)
        return (wave * volume * 32767).astype(np.int16)

    def generate_sawtooth(self, frequency: float, duration: float,
                          volume: float = 0.3) -> np.ndarray:
        """Generate a sawtooth wave"""
        num_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, num_samples, endpoint=False)
        wave = 2.0 * ((t * frequency) % 1.0) - 1.0
        return (wave * volume * 32767).astype(np.int16)

    def generate_triangle(self, frequency: float, duration: float,
                          volume: float = 0.3) -> np.ndarray:
        """Generate a triangle wave"""
        num_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, num_samples, endpoint=False)
        wave = 2.0 * np.abs(2.0 * ((t * frequency) % 1.0) - 1.0) - 1.0
        return (wave * volume * 32767).astype(np.int16)

    def generate_noise(self, duration: float, volume: float = 0.2) -> np.ndarray:
        """Generate white noise"""
        num_samples = int(self.sample_rate * duration)
        wave = np.random.uniform(-1.0, 1.0, num_samples)
        return (wave * volume * 32767).astype(np.int16)

    def apply_adsr(self, wave: np.ndarray, attack: float, decay: float,
                   sustain: float, release: float) -> np.ndarray:
        """Apply ADSR envelope to a wave"""
        num_samples = len(wave)
        duration = num_samples / self.sample_rate

        attack_samples = int(attack * self.sample_rate)
        decay_samples = int(decay * self.sample_rate)
        release_samples = int(release * self.sample_rate)
        sustain_samples = num_samples - attack_samples - decay_samples - release_samples

        if sustain_samples < 0:
            sustain_samples = 0
            # Adjust other phases proportionally
            total = attack_samples + decay_samples + release_samples
            if total > 0:
                scale = num_samples / total
                attack_samples = int(attack_samples * scale)
                decay_samples = int(decay_samples * scale)
                release_samples = num_samples - attack_samples - decay_samples

        envelope = np.zeros(num_samples)

        # Attack phase
        if attack_samples > 0:
            envelope[:attack_samples] = np.linspace(0, 1, attack_samples)

        # Decay phase
        decay_start = attack_samples
        decay_end = attack_samples + decay_samples
        if decay_samples > 0:
            envelope[decay_start:decay_end] = np.linspace(1, sustain, decay_samples)

        # Sustain phase
        sustain_end = decay_end + sustain_samples
        if sustain_samples > 0:
            envelope[decay_end:sustain_end] = sustain

        # Release phase
        if release_samples > 0 and sustain_end < num_samples:
            envelope[sustain_end:] = np.linspace(sustain, 0, num_samples - sustain_end)

        return (wave * envelope).astype(np.int16)

    def create_note(self, frequency: float, duration: float,
                    waveform: str = 'pulse', duty_cycle: float = 0.5,
                    volume: float = 0.3, attack: float = 0.01,
                    decay: float = 0.1, sustain: float = 0.7,
                    release: float = 0.1) -> pygame.mixer.Sound:
        """Create a complete note with waveform and envelope"""
        # Generate base waveform
        if waveform == 'pulse':
            wave = self.generate_pulse(frequency, duration, duty_cycle, volume)
        elif waveform == 'sawtooth':
            wave = self.generate_sawtooth(frequency, duration, volume)
        elif waveform == 'triangle':
            wave = self.generate_triangle(frequency, duration, volume)
        elif waveform == 'noise':
            wave = self.generate_noise(duration, volume)
        else:
            wave = self.generate_pulse(frequency, duration, duty_cycle, volume)

        # Apply envelope
        wave = self.apply_adsr(wave, attack, decay, sustain, release)

        # Convert to pygame Sound
        sound = pygame.mixer.Sound(buffer=wave.tobytes())
        return sound

    def note_to_frequency(self, note: str) -> float:
        """Convert note name (e.g., 'A4', 'C#3') to frequency"""
        notes = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5,
                 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}

        # Parse note name
        if len(note) == 2:
            note_name = note[0]
            octave = int(note[1])
        elif len(note) == 3:
            note_name = note[:2]
            octave = int(note[2])
        else:
            return 440.0  # Default to A4

        # Calculate frequency (A4 = 440 Hz)
        semitones = notes.get(note_name, 9) - 9 + (octave - 4) * 12
        frequency = 440.0 * (2.0 ** (semitones / 12.0))
        return frequency

    def get_cached_note(self, note: str, duration: float, waveform: str = 'pulse',
                        **kwargs) -> pygame.mixer.Sound:
        """Get a cached note sound or create it"""
        cache_key = f"{note}_{duration}_{waveform}"
        if cache_key not in self._sound_cache:
            freq = self.note_to_frequency(note)
            self._sound_cache[cache_key] = self.create_note(freq, duration, waveform, **kwargs)
        return self._sound_cache[cache_key]
