"""The mini games. Each is a function of the level (1-3), and returns when she has won.

Nobody can lose, nothing is timed, and a hint shows up when she waits or misses.
"""
from . import bakery, bath, memory, pancakes, park, roofs, song

GAMES = {"park": park.play, "roofs": roofs.play, "bath": bath.play, "pancakes": pancakes.play, "song": song.play,
         "memory": memory.play, "bakery": bakery.play}
