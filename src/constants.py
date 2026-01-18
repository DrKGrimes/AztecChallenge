"""
Game constants for Aztec Challenge
"""

# Display settings
NATIVE_WIDTH = 320
NATIVE_HEIGHT = 200
SCALE = 3
SCREEN_WIDTH = NATIVE_WIDTH * SCALE
SCREEN_HEIGHT = NATIVE_HEIGHT * SCALE
FPS = 60

# Game settings
STARTING_LIVES = 5
TOTAL_LEVELS = 7
TOTAL_PHASES = 4

# C64 Color Palette (Pepto palette - most accurate)
C64_COLORS = {
    'BLACK': (0, 0, 0),
    'WHITE': (255, 255, 255),
    'RED': (104, 55, 43),
    'CYAN': (112, 164, 178),
    'PURPLE': (111, 61, 134),
    'GREEN': (88, 141, 67),
    'BLUE': (53, 40, 121),
    'YELLOW': (184, 199, 111),
    'ORANGE': (111, 79, 37),
    'BROWN': (67, 57, 0),
    'LIGHT_RED': (154, 103, 89),
    'DARK_GREY': (68, 68, 68),
    'GREY': (108, 108, 108),
    'LIGHT_GREEN': (154, 210, 132),
    'LIGHT_BLUE': (108, 94, 181),
    'LIGHT_GREY': (149, 149, 149),
}

# Shorthand color references
BLACK = C64_COLORS['BLACK']
WHITE = C64_COLORS['WHITE']
RED = C64_COLORS['RED']
CYAN = C64_COLORS['CYAN']
PURPLE = C64_COLORS['PURPLE']
GREEN = C64_COLORS['GREEN']
BLUE = C64_COLORS['BLUE']
YELLOW = C64_COLORS['YELLOW']
ORANGE = C64_COLORS['ORANGE']
BROWN = C64_COLORS['BROWN']
LIGHT_RED = C64_COLORS['LIGHT_RED']
DARK_GREY = C64_COLORS['DARK_GREY']
GREY = C64_COLORS['GREY']
LIGHT_GREEN = C64_COLORS['LIGHT_GREEN']
LIGHT_BLUE = C64_COLORS['LIGHT_BLUE']
LIGHT_GREY = C64_COLORS['LIGHT_GREY']

# Phase difficulty multipliers
PHASE_CONFIG = {
    1: {'speed': 1.0, 'duration': 1.0, 'spawn_rate': 1.0},
    2: {'speed': 1.25, 'duration': 1.15, 'spawn_rate': 1.2},
    3: {'speed': 1.5, 'duration': 1.3, 'spawn_rate': 1.4},
    4: {'speed': 2.0, 'duration': 1.5, 'spawn_rate': 1.6},
}

# Level names
LEVEL_NAMES = {
    1: "THE GAUNTLET",
    2: "THE STAIRS",
    3: "THE TEMPLE",
    4: "THE VERMIN",
    5: "THE PIRANHAS",
    6: "FLOOR TRAPS",
    7: "THE BRIDGE",
}

# Audio settings
SAMPLE_RATE = 44100
AUDIO_CHANNELS = 2
AUDIO_BUFFER = 512

# Music settings
BASE_BPM = 100
MAX_BPM = 180
