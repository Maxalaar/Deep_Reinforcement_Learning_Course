"""Turn command-line options into what AntGridEnvironment expects (level file or generator)."""
from ant_grid_environment import RandomGridGenerator, RandomStartGenerator

GENERATORS = ["random_start", "random_grid"]


def make_level_source(level_path=None, generator_name=None):
    if generator_name is None:
        if level_path is None:
            raise SystemExit("give a level file or a --generator")
        return level_path
    if generator_name == "random_start":
        if level_path is None:
            raise SystemExit("--generator random_start needs a level file")
        return RandomStartGenerator(level_path)
    if generator_name == "random_grid":
        return RandomGridGenerator(height=8, width=8, number_of_walls=10, number_of_food=2, number_of_red_ants=1)
    raise SystemExit(f"unknown generator: {generator_name}")
