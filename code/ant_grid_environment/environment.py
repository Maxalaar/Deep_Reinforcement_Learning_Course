"""AntGrid: an ant game on a grid, following the Gymnasium API.

The agent controls the blue ant. It collects food (positive reward) while avoiding
red ants, which chase it and bite it. It can bite back to stun neighbouring red ants.

A level is described in a text file (see levels/):

    max_steps = 100            <- "key = value" parameters (optional)
    #######                    <- then the grid, one line per row
    #B..F.#
    #..R..#
    #######

Grid symbols:
    #  wall
    .  empty cell
    B  start of the blue ant (mandatory, exactly one)
    F  food (respawns on a random empty cell once eaten)
    R  red ant

The environment receives either a level (file path or Level object) or a level
generator (see level_generators.py), which is called at every reset.

Observation: array of shape (6, height, width), one channel per feature
    0 walls | 1 food | 2 blue ant | 3 active red ants | 4 stunned red ants
    5 health (constant plane equal to health / maximum health)
"""

from collections import deque
from dataclasses import dataclass
from pathlib import Path

import gymnasium
import numpy

UP, DOWN, LEFT, RIGHT, BITE = range(5)
ACTION_NAMES = ["up", "down", "left", "right", "bite"]
MOVES = {UP: (-1, 0), DOWN: (1, 0), LEFT: (0, -1), RIGHT: (0, 1)}
NUMBER_OF_CHANNELS = 6

WALL, EMPTY, BLUE_ANT, FOOD, RED_ANT = "#", ".", "B", "F", "R"

# Parameters accepted in level files, with their default value.
DEFAULT_PARAMETERS = {
    "max_steps": 100,          # maximum length of an episode
    "health": 10,              # health points of the blue ant
    "extra_food": 0,           # food placed at random in addition to the F cells
    "detection_radius": 4,     # distance at which a red ant starts chasing the blue ant
    "red_ant_speed": 0.75,     # probability that a red ant moves at each step
    "stun_duration": 3,        # number of steps a bitten red ant stays stunned
    "food_reward": 1.0,
    "damage_penalty": 0.2,     # per health point lost
    "death_penalty": 1.0,
}


# ======================================================================== levels
@dataclass
class Level:
    """A level: the grid (list of rows of symbols) and its parameters."""
    rows: list
    parameters: dict


def parse_level(text, source="level"):
    """Build a Level from the text of a level file."""
    parameters = dict(DEFAULT_PARAMETERS)
    rows = []
    for line_number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        if "=" in line:
            key, value = (part.strip() for part in line.split("=", 1))
            if key not in DEFAULT_PARAMETERS:
                raise ValueError(f"{source}:{line_number}: unknown parameter '{key}'")
            parameters[key] = type(DEFAULT_PARAMETERS[key])(value)
            continue
        unknown = set(line) - {WALL, EMPTY, BLUE_ANT, FOOD, RED_ANT}
        if unknown:
            raise ValueError(f"{source}:{line_number}: unknown symbol(s) {sorted(unknown)}")
        rows.append(line)
    check_rows(rows, source)
    return Level(rows, parameters)


def check_rows(rows, source="level"):
    if not rows:
        raise ValueError(f"{source}: no grid found")
    if len({len(row) for row in rows}) != 1:
        raise ValueError(f"{source}: all grid rows must have the same length")
    number_of_blue_ants = sum(row.count(BLUE_ANT) for row in rows)
    if number_of_blue_ants != 1:
        raise ValueError(f"{source}: exactly one blue ant B is required (found {number_of_blue_ants})")


def load_level(path):
    """Read a level file and return a Level."""
    return parse_level(Path(path).read_text(encoding="utf-8"), source=str(path))


# =================================================================== environment
class AntGridEnvironment(gymnasium.Env):
    metadata = {"render_modes": ["rgb_array"], "render_fps": 6}

    def __init__(self, level, render_mode=None, **parameter_overrides):
        """level: path of a level file, Level object, or generator (a function that takes
        a numpy random generator and returns a Level), called at every reset."""
        self.render_mode = render_mode
        self.parameter_overrides = parameter_overrides
        if callable(level):
            self.level_generator = level
            first_level = level(numpy.random.default_rng(0))
        else:
            self.level_generator = None
            first_level = level if isinstance(level, Level) else load_level(level)
        self._use_level(first_level)
        self.action_space = gymnasium.spaces.Discrete(len(ACTION_NAMES))
        self.observation_space = gymnasium.spaces.Box(
            0.0, 1.0, (NUMBER_OF_CHANNELS, self.height, self.width), numpy.float32)

    def _use_level(self, level):
        check_rows(level.rows)
        self.level = level
        self.parameters = {**level.parameters, **self.parameter_overrides}
        self.height, self.width = len(level.rows), len(level.rows[0])
        self.walls = numpy.array([[symbol == WALL for symbol in row] for row in level.rows])

        def cells(symbol):
            return [(r, c) for r, row in enumerate(level.rows) for c, s in enumerate(row) if s == symbol]

        self.blue_start = cells(BLUE_ANT)[0]
        self.food_start = cells(FOOD)
        self.red_start = cells(RED_ANT)

    # ---------------------------------------------------------------- helpers
    def _inside_and_free(self, position):
        row, column = position
        return 0 <= row < self.height and 0 <= column < self.width and not self.walls[row, column]

    @staticmethod
    def _distance(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def _random_empty_cell(self):
        occupied = {self.blue_position} | set(self.food) | {red["position"] for red in self.red_ants}
        free = [(int(r), int(c)) for r, c in zip(*numpy.nonzero(~self.walls)) if (r, c) not in occupied]
        return free[self.np_random.integers(len(free))]

    # -------------------------------------------------------------- Gymnasium
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        if self.level_generator is not None:
            shape = (self.height, self.width)
            self._use_level(self.level_generator(self.np_random))
            if (self.height, self.width) != shape:
                raise ValueError("a level generator must always produce grids of the same size")
        self.blue_position = self.blue_start
        self.food = list(self.food_start)
        self.red_ants = [dict(position=p, heading=int(self.np_random.integers(4)), stunned=0) for p in self.red_start]
        for _ in range(self.parameters["extra_food"]):
            self.food.append(self._random_empty_cell())
        self.blue_heading = DOWN
        self.health = self.parameters["health"]
        self.time_step = 0
        self.score = 0
        self.last_action_was_bite = False
        return self._observation(), self._information()

    def step(self, action):
        action = int(action)
        reward = 0.0
        self.time_step += 1
        self.last_action_was_bite = action == BITE

        # 1. action of the blue ant
        if action in MOVES:
            self.blue_heading = action
            row_offset, column_offset = MOVES[action]
            target = (self.blue_position[0] + row_offset, self.blue_position[1] + column_offset)
            if self._inside_and_free(target) and target not in {red["position"] for red in self.red_ants}:
                self.blue_position = target
        else:  # bite: stun the neighbouring red ants
            for red in self.red_ants:
                if self._distance(red["position"], self.blue_position) == 1:
                    red["stunned"] = self.parameters["stun_duration"]

        # 2. food
        if self.blue_position in self.food:
            self.food.remove(self.blue_position)
            reward += self.parameters["food_reward"]
            self.score += 1
            self.food.append(self._random_empty_cell())

        # 3. red ants: move, then bite
        for red in self.red_ants:
            if red["stunned"] > 0:
                red["stunned"] -= 1
            elif self.np_random.random() < self.parameters["red_ant_speed"]:
                self._move_red_ant(red)
        damage = sum(1 for red in self.red_ants
                     if red["stunned"] == 0 and self._distance(red["position"], self.blue_position) == 1)
        self.health -= damage
        reward -= self.parameters["damage_penalty"] * damage

        terminated = self.health <= 0
        if terminated:
            reward -= self.parameters["death_penalty"]
        truncated = self.time_step >= self.parameters["max_steps"]
        return self._observation(), reward, terminated, truncated, self._information()

    def _move_red_ant(self, red):
        blocked = {other["position"] for other in self.red_ants if other is not red} | set(self.food)

        def allowed(position):
            return self._inside_and_free(position) and position not in blocked and position != self.blue_position

        distance = self._distance(red["position"], self.blue_position)
        if distance <= self.parameters["detection_radius"]:  # chase
            candidates = []
            for heading, (row_offset, column_offset) in MOVES.items():
                position = (red["position"][0] + row_offset, red["position"][1] + column_offset)
                if allowed(position) and self._distance(position, self.blue_position) < distance:
                    candidates.append((heading, position))
            if candidates:
                red["heading"], red["position"] = candidates[self.np_random.integers(len(candidates))]
                return
        # patrol: keep heading, turn sometimes or when blocked
        if self.np_random.random() < 0.15:
            red["heading"] = int(self.np_random.integers(4))
        for _ in range(8):
            row_offset, column_offset = MOVES[red["heading"]]
            position = (red["position"][0] + row_offset, red["position"][1] + column_offset)
            if allowed(position):
                red["position"] = position
                return
            red["heading"] = int(self.np_random.integers(4))

    def _observation(self):
        observation = numpy.zeros((NUMBER_OF_CHANNELS, self.height, self.width), numpy.float32)
        observation[0] = self.walls
        for position in self.food:
            observation[1][position] = 1
        observation[2][self.blue_position] = 1
        for red in self.red_ants:
            observation[4 if red["stunned"] > 0 else 3][red["position"]] = 1
        observation[5] = self.health / self.parameters["health"]
        return observation

    def _information(self):
        return dict(score=self.score, health=self.health, step=self.time_step)

    # -------------------------------------------------------------- rendering
    def render(self, cell_size=48):
        return render_image(self, cell_size)

    def render_text(self):
        """Current grid with the level-file symbols (r = stunned red ant)."""
        grid = [[WALL if wall else EMPTY for wall in row] for row in self.walls]
        for row, column in self.food:
            grid[row][column] = FOOD
        for red in self.red_ants:
            grid[red["position"][0]][red["position"][1]] = "r" if red["stunned"] > 0 else RED_ANT
        grid[self.blue_position[0]][self.blue_position[1]] = BLUE_ANT
        return "\n".join("".join(row) for row in grid)


# ===================================================================== rendering
SAND = numpy.array([238, 214, 170])
SAND_DARK = numpy.array([228, 200, 152])
WALL_COLOR = numpy.array([110, 84, 62])
WALL_JOINT = numpy.array([90, 66, 48])
FOOD_COLOR = numpy.array([92, 170, 72])
BLUE_COLOR = numpy.array([40, 90, 200])
RED_COLOR = numpy.array([200, 50, 40])
STUNNED_COLOR = numpy.array([215, 160, 150])
BITE_COLOR = numpy.array([255, 230, 60])


def _disk(image, center_row, center_column, radius, color):
    rows, columns = numpy.ogrid[:image.shape[0], :image.shape[1]]
    image[(rows - center_row) ** 2 + (columns - center_column) ** 2 <= radius * radius] = color


def _draw_ant(image, top, left, cell_size, heading, color):
    """Stylised ant (abdomen, thorax, head, legs, antennae) facing its heading."""
    forward_row, forward_column = MOVES.get(heading, (1, 0))
    side_row, side_column = -forward_column, forward_row
    center_row, center_column = top + cell_size / 2, left + cell_size / 2
    scale = cell_size / 48
    leg_color = (color * 0.6).astype(int)
    for offset in (-1, 0, 1):  # legs
        for side in (-1, 1):
            for t in numpy.linspace(0, 1, 8):
                _disk(image,
                      center_row + offset * (6 + 3 * t) * scale * forward_row + side * t * 14 * scale * side_row,
                      center_column + offset * (6 + 3 * t) * scale * forward_column + side * t * 14 * scale * side_column,
                      1.3 * scale, leg_color)
    _disk(image, center_row - 11 * scale * forward_row, center_column - 11 * scale * forward_column, 8 * scale, color)
    _disk(image, center_row, center_column, 5.5 * scale, color)
    _disk(image, center_row + 10 * scale * forward_row, center_column + 10 * scale * forward_column, 5 * scale, color)
    for side in (-1, 1):  # antennae
        for t in numpy.linspace(0, 1, 6):
            _disk(image,
                  center_row + (14 + 6 * t) * scale * forward_row + side * 5 * t * scale * side_row,
                  center_column + (14 + 6 * t) * scale * forward_column + side * 5 * t * scale * side_column,
                  1.1 * scale, leg_color)


def render_image(environment, cell_size=48):
    """RGB image of the current state."""
    image = numpy.zeros((environment.height * cell_size, environment.width * cell_size, 3), numpy.uint8)
    for row in range(environment.height):
        for column in range(environment.width):
            top, left = row * cell_size, column * cell_size
            tile = image[top:top + cell_size, left:left + cell_size]
            if environment.walls[row, column]:
                tile[:] = WALL_COLOR
                tile[cell_size // 2 - 2:cell_size // 2 + 2, :] = WALL_JOINT
                tile[:, cell_size // 2 - 2:cell_size // 2 + 2] = WALL_JOINT
            else:
                tile[:] = SAND if (row + column) % 2 == 0 else SAND_DARK
    for row, column in environment.food:
        for row_offset, column_offset in [(-6, -5), (4, -7), (-3, 7), (7, 5)]:
            _disk(image, row * cell_size + cell_size / 2 + row_offset * cell_size / 48,
                  column * cell_size + cell_size / 2 + column_offset * cell_size / 48, 5 * cell_size / 48, FOOD_COLOR)
    for red in environment.red_ants:
        row, column = red["position"]
        _draw_ant(image, row * cell_size, column * cell_size, cell_size, red["heading"],
                  STUNNED_COLOR if red["stunned"] > 0 else RED_COLOR)
    row, column = environment.blue_position
    _draw_ant(image, row * cell_size, column * cell_size, cell_size, environment.blue_heading, BLUE_COLOR)
    if environment.last_action_was_bite:
        forward_row, forward_column = MOVES[environment.blue_heading]
        _disk(image, row * cell_size + cell_size / 2 + 20 * forward_row * cell_size / 48,
              column * cell_size + cell_size / 2 + 20 * forward_column * cell_size / 48, 4 * cell_size / 48, BITE_COLOR)
    return image


# ================================================================ frame stacking
class FrameStack(gymnasium.Wrapper):
    """Stack the last k observations along the channels: (k * 6, height, width)."""

    def __init__(self, environment, number_of_frames=4):
        super().__init__(environment)
        self.number_of_frames = number_of_frames
        self.frames = deque(maxlen=number_of_frames)
        channels, height, width = environment.observation_space.shape
        self.observation_space = gymnasium.spaces.Box(
            0.0, 1.0, (number_of_frames * channels, height, width), numpy.float32)

    def reset(self, **arguments):
        observation, information = self.env.reset(**arguments)
        for _ in range(self.number_of_frames):
            self.frames.append(observation)
        return numpy.concatenate(self.frames), information

    def step(self, action):
        observation, reward, terminated, truncated, information = self.env.step(action)
        self.frames.append(observation)
        return numpy.concatenate(self.frames), reward, terminated, truncated, information
