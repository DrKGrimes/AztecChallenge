#!/usr/bin/env python3
"""
Aztec Challenge - A Python/Pygame remake of the classic C64 game
By Paul Norman (original 1984), recreated 2024

Run this file to start the game:
    python main.py

Controls vary by level - press CONTROLS on the title screen for details.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.game import Game


def main():
    """Main entry point"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
