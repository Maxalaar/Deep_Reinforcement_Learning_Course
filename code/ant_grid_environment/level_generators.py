"""Level generators.

A generator is a function that takes a numpy random generator and returns a Level.
It is given to AntGridEnvironment instead of a level: it is called at every reset,
so every episode is played on a new grid.

    environment = AntGridEnvironment(RandomStartGenerator("levels/level_2_walls.txt"))
    environment = AntGridEnvironment(RandomGridGenerator(height=8, width=8, number_of_red_ants=1))
"""
import numpy

from .environment import (BLUE_ANT, DEFAULT_PARAMETERS, EMPTY, FOOD, MOVES, RED_ANT, WALL,
                                    Level, load_level)


def _free_cells(rows):
    return [(r, c) for r, row in enumerate(rows) for c, symbol in enumerate(row) if symbol != WALL]


def _all_free_cells_connected(rows):
    free = set(_free_cells(rows))
    if not free:
        return False
    start = next(iter(free))
    seen, to_visit = {start}, [start]
    while to_visit:
        row, column = to_visit.pop()
        for row_offset, column_offset in MOVES.values():
            neighbour = (row + row_offset, column + column_offset)
            if neighbour in free and neighbour not in seen:
                seen.add(neighbour)
                to_visit.append(neighbour)
    return len(seen) == len(free)


class RandomStartGenerator:
    """Keep the walls and parameters of an existing level, and draw at random the positions
    of the blue ant, the food and the red ants, keeping their number."""

    def __init__(self, level_path):
        self.level = load_level(level_path)

    def __call__(self, random_generator):
        rows = [[WALL if symbol == WALL else EMPTY for symbol in row] for row in self.level.rows]
        counts = {symbol: sum(row.count(symbol) for row in self.level.rows) for symbol in (BLUE_ANT, FOOD, RED_ANT)}
        free = _free_cells(self.level.rows)
        chosen = random_generator.choice(len(free), sum(counts.values()), replace=False)
        positions = iter(free[index] for index in chosen)
        for symbol, count in counts.items():
            for _ in range(count):
                row, column = next(positions)
                rows[row][column] = symbol
        return Level(["".join(row) for row in rows], dict(self.level.parameters))


class RandomGridGenerator:
    """Fully random grid: walls (all free cells stay connected), blue ant start,
    food and red ants drawn at random."""

    def __init__(self, height=8, width=8, number_of_walls=8, number_of_food=2, number_of_red_ants=0,
                 minimum_red_distance=3, **parameters):
        self.height, self.width = height, width
        self.number_of_walls = number_of_walls
        self.number_of_food = number_of_food
        self.number_of_red_ants = number_of_red_ants
        self.minimum_red_distance = minimum_red_distance
        unknown = set(parameters) - set(DEFAULT_PARAMETERS)
        if unknown:
            raise ValueError(f"unknown parameters: {sorted(unknown)}")
        self.parameters = {**DEFAULT_PARAMETERS, **parameters}

    def __call__(self, random_generator):
        while True:
            rows = [[EMPTY] * self.width for _ in range(self.height)]
            for index in random_generator.choice(self.height * self.width, self.number_of_walls, replace=False):
                rows[index // self.width][index % self.width] = WALL
            if not _all_free_cells_connected(rows):
                continue
            free = _free_cells(rows)
            order = random_generator.permutation(len(free))
            blue = free[order[0]]
            rows[blue[0]][blue[1]] = BLUE_ANT
            rest = [free[index] for index in order[1:]]
            far = [p for p in rest if abs(p[0] - blue[0]) + abs(p[1] - blue[1]) >= self.minimum_red_distance]
            if len(far) < self.number_of_red_ants:
                continue
            for row, column in far[:self.number_of_red_ants]:
                rows[row][column] = RED_ANT
            empty = [p for p in rest if rows[p[0]][p[1]] == EMPTY]
            for row, column in empty[:self.number_of_food]:
                rows[row][column] = FOOD
            return Level(["".join(row) for row in rows], dict(self.parameters))
