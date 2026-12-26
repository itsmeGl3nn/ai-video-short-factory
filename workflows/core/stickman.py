"""Actions shared by the scene and beat validators."""
from pathlib import Path

RIG = Path(__file__).with_name("stickman.js")
ACTIONS = ("wave", "walk", "run", "jump", "think", "point", "shrug", "celebrate")
