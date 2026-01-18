"""
Music player/sequencer for Aztec Challenge
Supports both synthesized SID-style music and audio file playback
"""
import pygame
import os
import time
from typing import Optional, Dict, List, Tuple
from .sid_synth import SIDSynth
from .aztec_theme import AZTEC_THEME_PATTERNS, AZTEC_THEME_STRUCTURE
from ..constants import BASE_BPM, MAX_BPM


class MusicPlayer:
    """Plays the Aztec Challenge theme with dynamic tempo"""

    # Supported audio file formats
    AUDIO_EXTENSIONS = ['.ogg', '.mp3', '.wav']

    def __init__(self):
        self.synth = SIDSynth()
        self.bpm = BASE_BPM
        self.playing = False
        self.intensity = 0.0  # 0.0 to 1.0, affects tempo
        self.current_track = None  # 'title' or 'game'

        # Audio file paths
        self.title_music_path: Optional[str] = None
        self.game_music_path: Optional[str] = None
        self.using_audio_file = False

        # Channels for synthesized voices
        self._bass_channel: Optional[pygame.mixer.Channel] = None
        self._lead_channel: Optional[pygame.mixer.Channel] = None
        self._arp_channel: Optional[pygame.mixer.Channel] = None

        # Playback state
        self._current_section = 0
        self._current_beat = 0.0
        self._last_update = 0.0
        self._note_queue: Dict[str, List] = {'bass': [], 'lead': [], 'arp': []}
        self._note_index: Dict[str, int] = {'bass': 0, 'lead': 0, 'arp': 0}

        # Try to find audio files
        self._find_audio_files()

        # Pre-generate some notes for performance (if no game music file)
        if not self.game_music_path:
            self._pregenerate_notes()

    def _find_audio_files(self):
        """Look for audio files for title and game music"""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))

        search_dirs = [
            project_root,
            os.path.join(project_root, 'assets'),
            os.path.join(project_root, 'assets', 'audio'),
            os.path.join(project_root, 'audio'),
        ]

        # Keywords to identify title vs game music
        title_keywords = ['title', '01', 'menu', 'intro']
        game_keywords = ['game', 'bgm', '02', 'ingame', 'in-game', 'level', 'play']

        for search_dir in search_dirs:
            if not os.path.exists(search_dir):
                continue

            for f in os.listdir(search_dir):
                f_lower = f.lower()
                for ext in self.AUDIO_EXTENSIONS:
                    if f_lower.endswith(ext):
                        full_path = os.path.join(search_dir, f)

                        # Check if it's title music
                        if not self.title_music_path:
                            if any(kw in f_lower for kw in title_keywords):
                                self.title_music_path = full_path
                                print(f"Found title music: {f}")

                        # Check if it's game music
                        if not self.game_music_path:
                            if any(kw in f_lower for kw in game_keywords):
                                self.game_music_path = full_path
                                self.using_audio_file = True
                                print(f"Found game music: {f}")

        # If we found game music but not title, use game for both
        if self.game_music_path and not self.title_music_path:
            self.title_music_path = self.game_music_path

        # If we found title but not game, use title for both
        if self.title_music_path and not self.game_music_path:
            self.game_music_path = self.title_music_path
            self.using_audio_file = True

        if not self.game_music_path:
            print("No audio files found, using synthesized music")

    def _pregenerate_notes(self):
        """Pre-generate commonly used notes"""
        common_notes = ['A2', 'E2', 'G2', 'F2', 'D2',
                        'A3', 'C4', 'E4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5',
                        'F4', 'G5', 'F5', 'A5']
        durations = [0.25, 0.5, 1.0]

        for note in common_notes:
            for duration in durations:
                for waveform in ['pulse', 'triangle']:
                    self.synth.get_cached_note(note, duration, waveform)

    def set_intensity(self, intensity: float):
        """Set music intensity (0.0 to 1.0) - affects tempo for synth"""
        self.intensity = max(0.0, min(1.0, intensity))
        self.bpm = BASE_BPM + (MAX_BPM - BASE_BPM) * self.intensity

    def play_title_music(self):
        """Start playing the title screen music"""
        self.stop()
        self.current_track = 'title'

        if self.title_music_path:
            try:
                pygame.mixer.music.load(self.title_music_path)
                pygame.mixer.music.set_volume(0.6)
                pygame.mixer.music.play(-1)
                self.playing = True
            except Exception as e:
                print(f"Error loading title music: {e}")

    def start(self):
        """Start playing the in-game music"""
        self.stop()
        self.playing = True
        self.current_track = 'game'
        self._current_section = 0
        self._current_beat = 0.0
        self._last_update = time.time()
        self._note_index = {'bass': 0, 'lead': 0, 'arp': 0}

        pygame.mixer.set_num_channels(8)

        if self.using_audio_file and self.game_music_path:
            try:
                pygame.mixer.music.load(self.game_music_path)
                pygame.mixer.music.set_volume(0.7)
                pygame.mixer.music.play(-1)
            except Exception as e:
                print(f"Error loading game music: {e}")
                self.using_audio_file = False
                self._start_synth()
        else:
            self._start_synth()

    def _start_synth(self):
        """Start synthesized music playback"""
        self._bass_channel = pygame.mixer.Channel(0)
        self._lead_channel = pygame.mixer.Channel(1)
        self._arp_channel = pygame.mixer.Channel(2)
        self._load_section(0)

    def stop(self):
        """Stop playing the music"""
        self.playing = False
        self.current_track = None
        pygame.mixer.music.stop()

        if self._bass_channel:
            self._bass_channel.stop()
        if self._lead_channel:
            self._lead_channel.stop()
        if self._arp_channel:
            self._arp_channel.stop()

    def _load_section(self, section_index: int):
        """Load notes for a song section"""
        if section_index >= len(AZTEC_THEME_STRUCTURE):
            section_index = 1

        section = AZTEC_THEME_STRUCTURE[section_index]
        self._current_section = section_index

        for voice in ['bass', 'lead', 'arp']:
            pattern_name = section.get(voice)
            if pattern_name and pattern_name in AZTEC_THEME_PATTERNS:
                self._note_queue[voice] = AZTEC_THEME_PATTERNS[pattern_name].copy()
            else:
                self._note_queue[voice] = []
            self._note_index[voice] = 0

    def update(self, dt: float):
        """Update music playback - call every frame"""
        if not self.playing:
            return

        # If using audio file for game music, nothing to update
        if self.using_audio_file and self.current_track == 'game':
            return

        # If playing title music (always audio file), nothing to update
        if self.current_track == 'title':
            return

        current_time = time.time()
        beats_per_second = self.bpm / 60.0
        beat_duration = 1.0 / beats_per_second

        elapsed = current_time - self._last_update
        self._current_beat += elapsed * beats_per_second
        self._last_update = current_time

        self._update_voice('bass', self._bass_channel, beat_duration)
        self._update_voice('lead', self._lead_channel, beat_duration)
        self._update_voice('arp', self._arp_channel, beat_duration)

        section = AZTEC_THEME_STRUCTURE[self._current_section]
        section_beats = section['duration']
        if self._current_beat >= section_beats:
            self._current_beat = 0.0
            self._load_section(self._current_section + 1)

    def _update_voice(self, voice: str, channel: Optional[pygame.mixer.Channel],
                      beat_duration: float):
        """Update a single voice"""
        if not channel or not self._note_queue[voice]:
            return

        notes = self._note_queue[voice]
        index = self._note_index[voice]

        if index >= len(notes):
            return

        note_beat = sum(n[1] for n in notes[:index])

        if self._current_beat >= note_beat:
            note_data = notes[index]
            note_name, note_duration, (waveform, duty, volume) = note_data
            duration_seconds = note_duration * beat_duration

            sound = self.synth.get_cached_note(
                note_name, duration_seconds, waveform,
                duty_cycle=duty, volume=volume,
                attack=0.01, decay=0.05, sustain=0.8, release=0.1
            )

            channel.play(sound)
            self._note_index[voice] = index + 1
