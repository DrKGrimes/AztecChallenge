"""
Aztec Challenge theme music data
Based on the iconic C64 SID tune by Paul Norman
"""

# Note: This is a recreation/approximation of the theme
# The original had a distinctive tribal/ritualistic feel

# Each pattern is a list of (note, duration_in_beats, voice_settings)
# Voice settings: (waveform, duty_cycle, volume)

BASS_SETTINGS = ('pulse', 0.25, 0.4)
LEAD_SETTINGS = ('pulse', 0.5, 0.35)
ARPEGGIO_SETTINGS = ('triangle', 0.5, 0.25)

# The main theme - a driving, tribal rhythm in A minor
AZTEC_THEME_PATTERNS = {
    # Bass line - pulsing root notes
    'bass_intro': [
        ('A2', 0.5, BASS_SETTINGS),
        ('A2', 0.5, BASS_SETTINGS),
        ('A2', 0.5, BASS_SETTINGS),
        ('A2', 0.5, BASS_SETTINGS),
        ('E2', 0.5, BASS_SETTINGS),
        ('E2', 0.5, BASS_SETTINGS),
        ('A2', 0.5, BASS_SETTINGS),
        ('A2', 0.5, BASS_SETTINGS),
    ],

    'bass_main': [
        ('A2', 0.25, BASS_SETTINGS),
        ('A2', 0.25, BASS_SETTINGS),
        ('A2', 0.25, BASS_SETTINGS),
        ('A2', 0.25, BASS_SETTINGS),
        ('G2', 0.25, BASS_SETTINGS),
        ('G2', 0.25, BASS_SETTINGS),
        ('F2', 0.25, BASS_SETTINGS),
        ('E2', 0.25, BASS_SETTINGS),
        ('A2', 0.25, BASS_SETTINGS),
        ('A2', 0.25, BASS_SETTINGS),
        ('A2', 0.25, BASS_SETTINGS),
        ('A2', 0.25, BASS_SETTINGS),
        ('D2', 0.25, BASS_SETTINGS),
        ('D2', 0.25, BASS_SETTINGS),
        ('E2', 0.25, BASS_SETTINGS),
        ('E2', 0.25, BASS_SETTINGS),
    ],

    # Lead melody - haunting minor melody
    'lead_intro': [
        ('A4', 1.0, LEAD_SETTINGS),
        ('E4', 0.5, LEAD_SETTINGS),
        ('A4', 0.5, LEAD_SETTINGS),
        ('C5', 1.0, LEAD_SETTINGS),
        ('B4', 0.5, LEAD_SETTINGS),
        ('A4', 0.5, LEAD_SETTINGS),
    ],

    'lead_main': [
        ('A4', 0.5, LEAD_SETTINGS),
        ('C5', 0.5, LEAD_SETTINGS),
        ('E5', 0.5, LEAD_SETTINGS),
        ('D5', 0.5, LEAD_SETTINGS),
        ('C5', 0.5, LEAD_SETTINGS),
        ('B4', 0.5, LEAD_SETTINGS),
        ('A4', 0.5, LEAD_SETTINGS),
        ('G4', 0.5, LEAD_SETTINGS),
        ('A4', 0.5, LEAD_SETTINGS),
        ('B4', 0.5, LEAD_SETTINGS),
        ('C5', 0.5, LEAD_SETTINGS),
        ('A4', 0.5, LEAD_SETTINGS),
        ('G4', 0.5, LEAD_SETTINGS),
        ('F4', 0.5, LEAD_SETTINGS),
        ('E4', 0.5, LEAD_SETTINGS),
        ('E4', 0.5, LEAD_SETTINGS),
    ],

    'lead_tension': [
        ('A4', 0.25, LEAD_SETTINGS),
        ('A4', 0.25, LEAD_SETTINGS),
        ('C5', 0.25, LEAD_SETTINGS),
        ('C5', 0.25, LEAD_SETTINGS),
        ('E5', 0.25, LEAD_SETTINGS),
        ('E5', 0.25, LEAD_SETTINGS),
        ('A5', 0.25, LEAD_SETTINGS),
        ('A5', 0.25, LEAD_SETTINGS),
        ('G5', 0.25, LEAD_SETTINGS),
        ('F5', 0.25, LEAD_SETTINGS),
        ('E5', 0.25, LEAD_SETTINGS),
        ('D5', 0.25, LEAD_SETTINGS),
        ('C5', 0.25, LEAD_SETTINGS),
        ('B4', 0.25, LEAD_SETTINGS),
        ('A4', 0.25, LEAD_SETTINGS),
        ('E4', 0.25, LEAD_SETTINGS),
    ],

    # Arpeggios - adding movement
    'arp_main': [
        ('A3', 0.25, ARPEGGIO_SETTINGS),
        ('C4', 0.25, ARPEGGIO_SETTINGS),
        ('E4', 0.25, ARPEGGIO_SETTINGS),
        ('A4', 0.25, ARPEGGIO_SETTINGS),
        ('G3', 0.25, ARPEGGIO_SETTINGS),
        ('B3', 0.25, ARPEGGIO_SETTINGS),
        ('D4', 0.25, ARPEGGIO_SETTINGS),
        ('G4', 0.25, ARPEGGIO_SETTINGS),
        ('F3', 0.25, ARPEGGIO_SETTINGS),
        ('A3', 0.25, ARPEGGIO_SETTINGS),
        ('C4', 0.25, ARPEGGIO_SETTINGS),
        ('F4', 0.25, ARPEGGIO_SETTINGS),
        ('E3', 0.25, ARPEGGIO_SETTINGS),
        ('G#3', 0.25, ARPEGGIO_SETTINGS),
        ('B3', 0.25, ARPEGGIO_SETTINGS),
        ('E4', 0.25, ARPEGGIO_SETTINGS),
    ],
}

# Song structure - sequence of patterns to play
AZTEC_THEME_STRUCTURE = [
    # Intro - bass only
    {'bass': 'bass_intro', 'lead': None, 'arp': None, 'duration': 4},
    # Main section with full arrangement
    {'bass': 'bass_main', 'lead': 'lead_intro', 'arp': None, 'duration': 4},
    {'bass': 'bass_main', 'lead': 'lead_main', 'arp': 'arp_main', 'duration': 4},
    {'bass': 'bass_main', 'lead': 'lead_main', 'arp': 'arp_main', 'duration': 4},
    # Tension section
    {'bass': 'bass_main', 'lead': 'lead_tension', 'arp': 'arp_main', 'duration': 4},
    {'bass': 'bass_main', 'lead': 'lead_tension', 'arp': 'arp_main', 'duration': 4},
]
