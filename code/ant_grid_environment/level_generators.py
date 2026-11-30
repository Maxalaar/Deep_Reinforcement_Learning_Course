"""Level generators.

A level generator is called at every reset of the environment with a numpy random
generator, and returns a new Level. Every episode is therefore played on a new grid.

To write a new generator, inherit from LevelGenerator and implement generate:

    class MyGenerator(LevelGenerator):
        def generate(self, random_generator):
            ...
            return Level(rows, parameters)

    environment = AntGridEnvironment(MyGenerator(...))
"""

from abc import ABC, abstractmethod

from .environment import (
    BLUE_ANT,
    DEFAULT_PARAMETERS,
    DIRECTIONS,
    EMPTY,
    FOOD,
    RED_ANT,
    WALL,
    Level,
)


class LevelGenerator(ABC):
    """Base class of all level generators. Extra keyword arguments are level parameters
    (max_steps, food_reward, death_penalty, ...; see DEFAULT_PARAMETERS)."""

    def __init__(self, **parameters):
        unknown = set(parameters) - set(DEFAULT_PARAMETERS)
        if unknown:
            raise ValueError(f"unknown parameters: {sorted(unknown)}")
        self.parameters = {**DEFAULT_PARAMETERS, **parameters}

    @abstractmethod
    def generate(self, random_generator):
        """Return a new Level."""

    def __call__(self, random_generator):
        return self.generate(random_generator)


class EmptyGenerator(LevelGenerator):
    """Empty grid of size_x columns and size_y rows, with the blue ant and the food
    (one by default) placed on different random cells."""

    def __init__(self, size_x, size_y, number_of_food=1, **parameters):
        super().__init__(**parameters)
        if size_x * size_y < 1 + number_of_food:
            raise ValueError("the grid is too small for the blue ant and the food")
        self.size_x, self.size_y = size_x, size_y
        self.number_of_food = number_of_food

    def generate(self, random_generator):
        rows = [[EMPTY] * self.size_x for _ in range(self.size_y)]
        cells = random_generator.choice(
            self.size_x * self.size_y,
            1 + self.number_of_food,
            replace=False,
        )
        rows[cells[0] // self.size_x][cells[0] % self.size_x] = BLUE_ANT
        for cell in cells[1:]:
            rows[cell // self.size_x][cell % self.size_x] = FOOD
        return Level(["".join(row) for row in rows], dict(self.parameters))


class PillarsGenerator(LevelGenerator):
    """Grid of size_x columns and size_y rows, with pillars (wall cells), the blue ant
    and the food, all placed on different random cells.

    The pillars never cut the grid in two: every free cell stays reachable.
    """

    def __init__(
        self,
        size_x,
        size_y,
        number_of_pillars=4,
        number_of_food=1,
        **parameters,
    ):
        super().__init__(**parameters)
        if size_x * size_y < number_of_pillars + 1 + number_of_food:
            raise ValueError(
                "the grid is too small for the pillars, the blue ant and the food",
            )
        self.size_x, self.size_y = size_x, size_y
        self.number_of_pillars = number_of_pillars
        self.number_of_food = number_of_food

    def generate(self, random_generator):
        while True:
            cells = random_generator.choice(
                self.size_x * self.size_y,
                self.number_of_pillars + 1 + self.number_of_food,
                replace=False,
            )
            rows = [[EMPTY] * self.size_x for _ in range(self.size_y)]
            for cell in cells[: self.number_of_pillars]:
                rows[cell // self.size_x][cell % self.size_x] = WALL
            if all_free_cells_connected(rows):
                break
        blue_ant_cell, *food_cells = cells[self.number_of_pillars :]
        rows[blue_ant_cell // self.size_x][blue_ant_cell % self.size_x] = BLUE_ANT
        for cell in food_cells:
            rows[cell // self.size_x][cell % self.size_x] = FOOD
        return Level(["".join(row) for row in rows], dict(self.parameters))


def all_free_cells_connected(rows):
    """True if every non-wall cell can be reached from every other one."""
    free = {
        (r, c)
        for r, row in enumerate(rows)
        for c, symbol in enumerate(row)
        if symbol != WALL
    }
    if not free:
        return False
    start = next(iter(free))
    seen, to_visit = {start}, [start]
    while to_visit:
        row, column = to_visit.pop()
        for row_offset, column_offset in DIRECTIONS.values():
            neighbour = (row + row_offset, column + column_offset)
            if neighbour in free and neighbour not in seen:
                seen.add(neighbour)
                to_visit.append(neighbour)
    return len(seen) == len(free)


class ArenaGenerator(LevelGenerator):
    """Grid of size_x columns and size_y rows with, at random: pillars (wall cells),
    the blue ant, food and red ants.

    The pillars never cut the grid in two, and the red ants start at least
    `minimum_red_distance` cells away from the blue ant.
    """

    def __init__(
        self,
        size_x,
        size_y,
        number_of_food=1,
        number_of_pillars=0,
        number_of_red_ants=0,
        minimum_red_distance=3,
        **parameters,
    ):
        super().__init__(**parameters)
        self.size_x, self.size_y = size_x, size_y
        self.number_of_food = number_of_food
        self.number_of_pillars = number_of_pillars
        self.number_of_red_ants = number_of_red_ants
        self.minimum_red_distance = minimum_red_distance

    def generate(self, random_generator):
        while True:  # draw until the constraints are met
            # all the cells of the grid, in a random order: (row, column)
            cells = [
                (int(cell) // self.size_x, int(cell) % self.size_x)
                for cell in random_generator.permutation(self.size_x * self.size_y)
            ]
            rows = [[EMPTY] * self.size_x for _ in range(self.size_y)]

            # 1. pillars, which must not cut the grid in two
            pillars, free = (
                cells[: self.number_of_pillars],
                cells[self.number_of_pillars :],
            )
            for row, column in pillars:
                rows[row][column] = WALL
            if not all_free_cells_connected(rows):
                continue

            # 2. the blue ant, then the red ants far enough from it
            blue_ant, others = free[0], free[1:]
            far = [
                cell
                for cell in others
                if abs(cell[0] - blue_ant[0]) + abs(cell[1] - blue_ant[1])
                >= self.minimum_red_distance
            ]
            if len(far) < self.number_of_red_ants:
                continue
            red_ants = far[: self.number_of_red_ants]

            # 3. the food, on cells that are still empty
            empty = [cell for cell in others if cell not in red_ants]
            if len(empty) < self.number_of_food:
                continue
            food = empty[: self.number_of_food]

            rows[blue_ant[0]][blue_ant[1]] = BLUE_ANT
            for row, column in red_ants:
                rows[row][column] = RED_ANT
            for row, column in food:
                rows[row][column] = FOOD
            return Level(["".join(row) for row in rows], dict(self.parameters))
