"""
main.py – entry point for Birth (2D ARPG prototype).
"""

import pygame
from game import Game


def main() -> None:
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
