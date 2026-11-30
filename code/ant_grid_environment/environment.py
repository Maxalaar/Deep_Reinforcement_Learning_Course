"""AntGrid: an ant game on a grid, following the Gymnasium API.

The agent controls the blue ant. Rules of one step:
    1. The blue ant acts: it moves one cell (up, down, left, right), or attacks the
       neighbouring cell in one direction, which kills the red ant standing there.
    2. If it is on a food cell, it eats it: reward +1.
    3. Each red ant moves one cell. With probability `red_ant_randomness` it moves in
       a random direction, otherwise it takes a step along the shortest path to the
       blue ant. Red ants cannot attack.
    4. If a red ant is on the same cell as the blue ant, the blue ant is caught: it
       dies, reward -1, end of the episode.
The episode also ends when all the food has been eaten, or after max_steps steps.

Levels are produced by level generators (see level_generators.py), called at every
reset. A level is a grid of symbols:
    #  wall
    .  empty cell
    B  start of the blue ant (mandatory, exactly one)
    F  food
    R  red ant

Observation: the view of the blue ant, shape (1, 7, 7): the square of
vision_size x vision_size cells centred on the blue ant, with one integer code per
cell:
    -1 outside the grid | 0 empty | 1 food | 2 wall | 3 red ant
    4 empty cell already visited by the blue ant (its pheromone trail)
The observation does not depend on the size of the grid, so a policy trained on one
grid size can be used on another. With stacked_observations=k (1 by default), the
observation stacks the last k views, shape (k, 7, 7), which shows how things move.

Pheromone trail: like real ants, the blue ant marks every cell it walks on during an
episode (code 4 when the cell is empty). This trail is a memory written in the
environment: it shows which places the blue ant has already explored.
"""

from collections import deque
from dataclasses import dataclass

import gymnasium
import numpy

UP, DOWN, LEFT, RIGHT, ATTACK_UP, ATTACK_DOWN, ATTACK_LEFT, ATTACK_RIGHT = range(8)
ACTION_NAMES = [
    "up",
    "down",
    "left",
    "right",
    "attack up",
    "attack down",
    "attack left",
    "attack right",
]
DIRECTIONS = {UP: (-1, 0), DOWN: (1, 0), LEFT: (0, -1), RIGHT: (0, 1)}
MOVES = DIRECTIONS
ATTACKS = {ATTACK_UP: UP, ATTACK_DOWN: DOWN, ATTACK_LEFT: LEFT, ATTACK_RIGHT: RIGHT}

# Observation codes
OUTSIDE_CODE, EMPTY_CODE, FOOD_CODE, WALL_CODE, RED_ANT_CODE, VISITED_CODE = range(
    -1,
    5,
)

WALL, EMPTY, BLUE_ANT, FOOD, RED_ANT = "#", ".", "B", "F", "R"

# Level parameters, with their default value.
DEFAULT_PARAMETERS = {
    "max_steps": 100,  # maximum length of an episode
    "food_reward": 1.0,  # reward for each food eaten
    "death_penalty": 1.0,  # penalty when the blue ant is caught
    # probability that a red ant moves at random instead of chasing the blue ant
    # (1: always random, 0: always along the shortest path to the blue ant)
    "red_ant_randomness": 1.0,
}


# ======================================================================== levels
@dataclass
class Level:
    """A level: the grid (list of rows of symbols) and its parameters."""

    rows: list
    parameters: dict


def check_rows(rows, source="level"):
    if not rows:
        raise ValueError(f"{source}: no grid found")
    if len({len(row) for row in rows}) != 1:
        raise ValueError(f"{source}: all grid rows must have the same length")
    number_of_blue_ants = sum(row.count(BLUE_ANT) for row in rows)
    if number_of_blue_ants != 1:
        raise ValueError(
            f"{source}: exactly one blue ant B is required "
            f"(found {number_of_blue_ants})",
        )


# =================================================================== environment
class AntGridEnvironment(gymnasium.Env):
    metadata = {"render_modes": ["rgb_array"], "render_fps": 6}

    def __init__(
        self,
        level,
        vision_size=7,
        stacked_observations=1,
        pheromone=True,
        render_mode=None,
        **parameter_overrides,
    ):
        """Create the environment.

        level: a level generator (called at every reset with a numpy random
            generator, it returns a Level), or a fixed Level.
        vision_size: side of the square seen by the blue ant (odd, so that the ant is
            at its centre).
        stacked_observations: number of last views stacked in the observation.
        pheromone: if True, the cells already visited by the blue ant are marked in
            the observation (code 4).
        parameter_overrides: level parameters that replace those of the levels
            (for example red_ant_randomness=0.5).
        """
        if vision_size % 2 == 0:
            raise ValueError(
                "vision_size must be odd so that the blue ant is at the centre",
            )
        self.vision_size = vision_size
        self.stacked_observations = stacked_observations
        self.pheromone = pheromone
        self.render_mode = render_mode
        self.parameter_overrides = parameter_overrides
        if callable(level):
            self.level_generator = level
            first_level = level(numpy.random.default_rng(0))
        else:
            self.level_generator = None
            first_level = level
        self._use_level(first_level)
        self.action_space = gymnasium.spaces.Discrete(len(ACTION_NAMES))
        self.observation_space = gymnasium.spaces.Box(
            OUTSIDE_CODE,
            VISITED_CODE if pheromone else RED_ANT_CODE,
            (stacked_observations, vision_size, vision_size),
            numpy.int8,
        )
        self.views = deque(maxlen=stacked_observations)

    def _use_level(self, level):
        check_rows(level.rows)
        self.level = level
        self.parameters = {**level.parameters, **self.parameter_overrides}
        self.height, self.width = len(level.rows), len(level.rows[0])
        self.walls = numpy.array(
            [[symbol == WALL for symbol in row] for row in level.rows],
        )

        def cells(symbol):
            return [
                (r, c)
                for r, row in enumerate(level.rows)
                for c, s in enumerate(row)
                if s == symbol
            ]

        self.blue_start = cells(BLUE_ANT)[0]
        self.food_start = cells(FOOD)
        self.red_start = cells(RED_ANT)

    # ---------------------------------------------------------------- helpers
    def _inside_and_free(self, position):
        row, column = position
        return (
            0 <= row < self.height
            and 0 <= column < self.width
            and not self.walls[row, column]
        )

    @staticmethod
    def _neighbour(position, direction):
        row_offset, column_offset = DIRECTIONS[direction]
        return position[0] + row_offset, position[1] + column_offset

    def _red_ant_positions(self):
        return {red["position"] for red in self.red_ants}

    # -------------------------------------------------------------- Gymnasium
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        if self.level_generator is not None:
            self._use_level(self.level_generator(self.np_random))
        self.blue_position = self.blue_start
        self.blue_heading = DOWN
        self.visited = {self.blue_position}  # cells of the pheromone trail
        self.food = list(self.food_start)
        self.red_ants = [
            {"position": position, "heading": DOWN} for position in self.red_start
        ]
        self.time_step = 0
        self.score = 0
        self.last_attack = None
        self.dead = False
        self.views.clear()
        for _ in range(self.stacked_observations):
            self.views.append(self._view())
        return self._observation(), self._information()

    def step(self, action):
        action = int(action)
        reward = 0.0
        self.time_step += 1
        self.last_attack = None

        # 1. action of the blue ant
        if action in MOVES:
            self.blue_heading = action
            target = self._neighbour(self.blue_position, action)
            if self._inside_and_free(target):
                self.blue_position = target
                self.visited.add(target)
        else:  # attack: kill the red ant on the neighbouring cell in that direction
            direction = ATTACKS[action]
            self.blue_heading = direction
            target = self._neighbour(self.blue_position, direction)
            self.last_attack = target
            self.red_ants = [red for red in self.red_ants if red["position"] != target]

        # 2. food
        if self.blue_position in self.food:
            self.food.remove(self.blue_position)
            reward += self.parameters["food_reward"]
            self.score += 1

        # 3. red ants move (unless the blue ant just walked onto one of them)
        if self.blue_position not in self._red_ant_positions():
            # shortest paths are only needed if some red ants may chase the blue ant
            chasing = self.red_ants and self.parameters["red_ant_randomness"] < 1
            distances = self._distances_to_blue_ant() if chasing else {}
            for red in self.red_ants:
                self._move_red_ant(red, distances)

        # 4. the blue ant is caught if a red ant is on its cell
        self.dead = self.blue_position in self._red_ant_positions()
        if self.dead:
            reward -= self.parameters["death_penalty"]

        terminated = self.dead or not self.food
        truncated = not terminated and self.time_step >= self.parameters["max_steps"]
        self.views.append(self._view())
        return self._observation(), reward, terminated, truncated, self._information()

    # ---------------------------------------------------------------- red ants
    def _distances_to_blue_ant(self):
        """Number of steps from every free cell to the blue ant, around the walls
        (breadth-first search starting from the blue ant)."""
        distances = {self.blue_position: 0}
        to_visit = deque([self.blue_position])
        while to_visit:
            position = to_visit.popleft()
            for direction in DIRECTIONS:
                neighbour = self._neighbour(position, direction)
                if self._inside_and_free(neighbour) and neighbour not in distances:
                    distances[neighbour] = distances[position] + 1
                    to_visit.append(neighbour)
        return distances

    def _move_red_ant(self, red, distances):
        others = {other["position"] for other in self.red_ants if other is not red}
        possible = [
            direction
            for direction in DIRECTIONS
            if self._inside_and_free(self._neighbour(red["position"], direction))
            and self._neighbour(red["position"], direction) not in others
        ]
        if not possible:
            return
        if self.np_random.random() < self.parameters["red_ant_randomness"]:
            # random move
            direction = possible[self.np_random.integers(len(possible))]
        else:
            # step along the shortest path: the neighbour closest to the blue ant
            direction = min(
                possible,
                key=lambda d: distances.get(
                    self._neighbour(red["position"], d),
                    float("inf"),
                ),
            )
        red["heading"] = direction
        red["position"] = self._neighbour(red["position"], direction)

    # ------------------------------------------------------------ observations
    def vision_window(self):
        """(top, left) grid coordinates of the square seen by the blue ant.

        The square may lie partly outside the grid.
        """
        radius = self.vision_size // 2
        return self.blue_position[0] - radius, self.blue_position[1] - radius

    def _view(self):
        """Square of vision_size x vision_size codes centred on the blue ant."""
        codes = numpy.full((self.height, self.width), EMPTY_CODE, numpy.int8)
        if self.pheromone:
            for position in self.visited:
                codes[position] = VISITED_CODE
        codes[self.walls] = WALL_CODE
        for position in self.food:
            codes[position] = FOOD_CODE
        for red in self.red_ants:
            codes[red["position"]] = RED_ANT_CODE
        view = numpy.full(
            (self.vision_size, self.vision_size),
            OUTSIDE_CODE,
            numpy.int8,
        )
        top, left = self.vision_window()
        for row in range(self.vision_size):
            for column in range(self.vision_size):
                grid_row, grid_column = top + row, left + column
                if 0 <= grid_row < self.height and 0 <= grid_column < self.width:
                    view[row, column] = codes[grid_row, grid_column]
        return view

    def _observation(self):
        return numpy.stack(self.views)

    def _information(self):
        return {
            "score": self.score,
            "step": self.time_step,
            "dead": self.dead,
            "food_left": len(self.food),
        }

    # -------------------------------------------------------------- rendering
    def render(self, cell_size=None, show_vision=True):
        """RGB image of the current state. By default, the cells are smaller on large
        grids, so that the image is at most about 500 pixels wide. show_vision draws
        the field of view of the blue ant."""
        if cell_size is None:
            cell_size = max(16, min(48, 500 // max(self.height, self.width)))
        return render_image(self, cell_size, show_vision)

    def render_text(self):
        """Current grid with the level symbols."""
        grid = [[WALL if wall else EMPTY for wall in row] for row in self.walls]
        for row, column in self.food:
            grid[row][column] = FOOD
        grid[self.blue_position[0]][self.blue_position[1]] = BLUE_ANT
        for red in self.red_ants:
            grid[red["position"][0]][red["position"][1]] = RED_ANT
        return "\n".join("".join(row) for row in grid)


# ===================================================================== rendering
SAND = numpy.array([238, 214, 170])
SAND_DARK = numpy.array([228, 200, 152])
WALL_COLOR = numpy.array([110, 84, 62])
WALL_JOINT = numpy.array([90, 66, 48])
FOOD_COLOR = numpy.array([92, 170, 72])
BLUE_COLOR = numpy.array([40, 90, 200])
RED_COLOR = numpy.array([200, 50, 40])
ATTACK_COLOR = numpy.array([255, 230, 60])
VISION_COLOR = numpy.array([60, 120, 230])
TRAIL_COLOR = numpy.array([150, 185, 240])


def _disk(image, center_row, center_column, radius, color):
    """Paint a disk, only computed in the small square around it (fast)."""
    top = max(int(center_row - radius), 0)
    bottom = min(int(center_row + radius) + 2, image.shape[0])
    left = max(int(center_column - radius), 0)
    right = min(int(center_column + radius) + 2, image.shape[1])
    rows, columns = numpy.ogrid[top:bottom, left:right]
    inside = (rows - center_row) ** 2 + (
        columns - center_column
    ) ** 2 <= radius * radius
    image[top:bottom, left:right][inside] = color


def _draw_ant(image, top, left, cell_size, heading, color):
    """Stylised ant (abdomen, thorax, head, legs, antennae) facing its heading."""
    forward_row, forward_column = DIRECTIONS.get(heading, (1, 0))
    side_row, side_column = -forward_column, forward_row
    center_row, center_column = top + cell_size / 2, left + cell_size / 2
    scale = cell_size / 48
    leg_color = (color * 0.6).astype(int)
    for offset in (-1, 0, 1):  # legs
        for side in (-1, 1):
            for t in numpy.linspace(0, 1, 8):
                _disk(
                    image,
                    center_row
                    + offset * (6 + 3 * t) * scale * forward_row
                    + side * t * 14 * scale * side_row,
                    center_column
                    + offset * (6 + 3 * t) * scale * forward_column
                    + side * t * 14 * scale * side_column,
                    1.3 * scale,
                    leg_color,
                )
    _disk(
        image,
        center_row - 11 * scale * forward_row,
        center_column - 11 * scale * forward_column,
        8 * scale,
        color,
    )
    _disk(image, center_row, center_column, 5.5 * scale, color)
    _disk(
        image,
        center_row + 10 * scale * forward_row,
        center_column + 10 * scale * forward_column,
        5 * scale,
        color,
    )
    for side in (-1, 1):  # antennae
        for t in numpy.linspace(0, 1, 6):
            _disk(
                image,
                center_row
                + (14 + 6 * t) * scale * forward_row
                + side * 5 * t * scale * side_row,
                center_column
                + (14 + 6 * t) * scale * forward_column
                + side * 5 * t * scale * side_column,
                1.1 * scale,
                leg_color,
            )


def render_image(environment, cell_size=48, show_vision=True):
    """RGB image of the current state, with the field of view of the blue ant."""
    image = numpy.zeros(
        (environment.height * cell_size, environment.width * cell_size, 3),
        numpy.uint8,
    )
    for row in range(environment.height):
        for column in range(environment.width):
            top, left = row * cell_size, column * cell_size
            tile = image[top : top + cell_size, left : left + cell_size]
            if environment.walls[row, column]:
                tile[:] = WALL_COLOR
                tile[cell_size // 2 - 2 : cell_size // 2 + 2, :] = WALL_JOINT
                tile[:, cell_size // 2 - 2 : cell_size // 2 + 2] = WALL_JOINT
            else:
                tile[:] = SAND if (row + column) % 2 == 0 else SAND_DARK
            if environment.pheromone and (row, column) in environment.visited:
                tile[:] = (0.5 * tile + 0.5 * TRAIL_COLOR).astype(numpy.uint8)
    if show_vision:  # field of view of the blue ant: blue tint and blue border
        vision_color = VISION_COLOR
        top, left = environment.vision_window()
        pixel_top, pixel_left = max(top, 0) * cell_size, max(left, 0) * cell_size
        pixel_bottom = (
            min(top + environment.vision_size, environment.height) * cell_size
        )
        pixel_right = min(left + environment.vision_size, environment.width) * cell_size
        window = image[pixel_top:pixel_bottom, pixel_left:pixel_right]
        window[:] = (0.75 * window + 0.25 * vision_color).astype(numpy.uint8)
        border = max(2, cell_size // 16)
        if top >= 0:
            window[:border] = vision_color
        if top + environment.vision_size <= environment.height:
            window[-border:] = vision_color
        if left >= 0:
            window[:, :border] = vision_color
        if left + environment.vision_size <= environment.width:
            window[:, -border:] = vision_color

    for row, column in environment.food:
        for row_offset, column_offset in [(-6, -5), (4, -7), (-3, 7), (7, 5)]:
            _disk(
                image,
                row * cell_size + cell_size / 2 + row_offset * cell_size / 48,
                column * cell_size + cell_size / 2 + column_offset * cell_size / 48,
                5 * cell_size / 48,
                FOOD_COLOR,
            )
    row, column = environment.blue_position
    _draw_ant(
        image,
        row * cell_size,
        column * cell_size,
        cell_size,
        environment.blue_heading,
        BLUE_COLOR,
    )
    for red in environment.red_ants:
        red_row, red_column = red["position"]
        _draw_ant(
            image,
            red_row * cell_size,
            red_column * cell_size,
            cell_size,
            red["heading"],
            RED_COLOR,
        )
    if environment.last_attack is not None:  # yellow mark on the attacked cell
        attack_row, attack_column = environment.last_attack
        if (
            0 <= attack_row < environment.height
            and 0 <= attack_column < environment.width
        ):
            _disk(
                image,
                attack_row * cell_size + cell_size / 2,
                attack_column * cell_size + cell_size / 2,
                9 * cell_size / 48,
                ATTACK_COLOR,
            )
    return image
