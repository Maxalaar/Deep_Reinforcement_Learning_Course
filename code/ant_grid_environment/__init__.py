"""AntGrid: an ant game on a grid, following the Gymnasium API."""
from pathlib import Path

from .environment import ACTION_NAMES, AntGridEnvironment, FrameStack, Level, load_level, parse_level
from .level_generators import RandomGridGenerator, RandomStartGenerator

LEVELS_DIRECTORY = Path(__file__).parent / "levels"
