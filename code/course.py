"""Everything the tutorial notebooks use, imported at once with:

from course import *
"""

import matplotlib.pyplot as plt
import numpy
import torch
from IPython.display import Image, Markdown, display
from torch import nn

from ant_grid_environment import (
    ACTION_NAMES,
    BLUE_ANT,
    EMPTY,
    FOOD,
    RED_ANT,
    WALL,
    AntGridEnvironment,
    ArenaGenerator,
    EmptyGenerator,
    Level,
    LevelGenerator,
    PillarsGenerator,
    all_free_cells_connected,
)
from policy import AbstractPolicy, QDeepPolicy, QTabularPolicy, RandomPolicy
from utilities import (
    Episode,
    ResultsTable,
    annotate_returns,
    annotate_rewards,
    annotate_steps,
    evaluate_policy,
    make_episode,
    make_episodes,
    plot_history,
    plot_statistics,
    print_statistics,
    print_triplets,
    show_levels,
)

__all__ = [
    "ACTION_NAMES",
    "BLUE_ANT",
    "EMPTY",
    "FOOD",
    "RED_ANT",
    "WALL",
    "AbstractPolicy",
    "AntGridEnvironment",
    "ArenaGenerator",
    "EmptyGenerator",
    "Episode",
    "Image",
    "Level",
    "LevelGenerator",
    "Markdown",
    "PillarsGenerator",
    "QDeepPolicy",
    "QTabularPolicy",
    "RandomPolicy",
    "ResultsTable",
    "all_free_cells_connected",
    "annotate_returns",
    "annotate_rewards",
    "annotate_steps",
    "display",
    "evaluate_policy",
    "make_episode",
    "make_episodes",
    "nn",
    "numpy",
    "plot_history",
    "plot_statistics",
    "plt",
    "print_statistics",
    "print_triplets",
    "show_levels",
    "torch",
]
