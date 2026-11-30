"""Generate the figures and GIFs of the course slides (written to ../cours/figures/).

The policies and the train function are taken from the correction notebook, so that
the slides show exactly what the tutorial does. All the GIFs have the same square
size. Run from any folder (about 5 minutes):

    python code/make_course_figures.py
"""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE))
from ant_grid_environment import (  # noqa: E402
    AntGridEnvironment,
    ArenaGenerator,
    EmptyGenerator,
    Level,
    PillarsGenerator,
)
from ant_grid_environment.environment import DEFAULT_PARAMETERS, MOVES  # noqa: E402
from utilities import annotate_returns, evaluate_policy, make_episode, save_video  # noqa: E402

FIGURES = CODE.parent / "cours" / "figures"
CORRECTION = CODE / "travaux_diriges" / "travaux_diriges_correction.ipynb"
DEFINITIONS = (
    "class RandomPolicy",
    "class QTabularPolicy",
    "def compute_returns",
    "def train(",
    "class QNetwork",
)
SIZE = 420  # side of every GIF frame, in pixels


def load_notebook_definitions():
    """Run the cells of the correction notebook that define the policies and train."""
    namespace = {"__name__": "__main__"}
    exec("from course import *", namespace)
    notebook = json.loads(CORRECTION.read_text(encoding="utf-8"))
    for cell in notebook["cells"]:
        source = "".join(cell["source"])
        if cell["cell_type"] == "code" and source.startswith(DEFINITIONS):
            exec(source, namespace)
    return namespace


def square(frame, lines=None):
    """Resize a frame to SIZE x SIZE and write optional lines of text at its bottom."""
    image = Image.fromarray(frame).resize((SIZE, SIZE), Image.NEAREST)
    if lines:
        font = ImageFont.load_default(size=17)
        draw = ImageDraw.Draw(image, "RGBA")
        height = 10 + 22 * len(lines)
        draw.rectangle((0, SIZE - height, SIZE, SIZE), fill=(255, 255, 255, 215))
        for index, line in enumerate(lines):
            draw.text((10, SIZE - height + 5 + 22 * index), line, fill=(30, 30, 30),
                      font=font)  # fmt: skip
    return numpy.asarray(image.convert("RGB"))


def gif(environment, policy, name, number_of_episodes=4, explore=False, keep=None,
        annotate=None, gamma=None, maximum_attempts=300):  # fmt: skip
    """Save episodes of a policy as a square GIF. keep selects the episodes to show
    (if not enough are found, the other ones fill the GIF)."""
    kept, others = [], []
    for _ in range(maximum_attempts):
        episode = make_episode(environment, policy, explore=explore, gamma=gamma, record=True)
        (kept if keep is None or keep(episode) else others).append(episode)
        if len(kept) == number_of_episodes:
            break
    episodes = (kept + others)[:number_of_episodes]
    frames = []
    for episode in episodes:
        for t, frame in enumerate(episode.frames):
            frames.append(square(frame, annotate(episode, t) if annotate else None))
        frames += [frames[-1]] * 5  # short pause at the end of each episode
    save_video(frames, FIGURES / name)
    print(f"   {name}: {len(kept)} episodes kept out of {len(kept) + len(others)}")


def success(episode):
    return episode.information["food_left"] == 0


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    for old in list(FIGURES.glob("*.png")) + list(FIGURES.glob("*.gif")):
        old.unlink()
    notebook = load_notebook_definitions()
    QDeepPolicy, QTabularPolicy = notebook["QDeepPolicy"], notebook["QTabularPolicy"]
    RandomPolicy, train = notebook["RandomPolicy"], notebook["train"]

    def random_policy(environment):
        return RandomPolicy(environment.observation_space, environment.action_space)

    def deep_policy(environment):
        return QDeepPolicy(environment.observation_space, environment.action_space)

    def curriculum(policy, stages):
        for size, pillars, maximum_steps, iterations, epsilon_start in stages:
            generator = ArenaGenerator(size, size, number_of_food=1,
                                       number_of_pillars=pillars, max_steps=maximum_steps)  # fmt: skip
            train(AntGridEnvironment(generator), policy, number_of_iterations=iterations,
                  epsilon_start=epsilon_start, print_every=10_000)  # fmt: skip

    # 1. Before and after learning, on 10 x 10 grids with pillars
    print("1. before / after")
    hook_environment = AntGridEnvironment(
        ArenaGenerator(10, 10, number_of_food=1, number_of_pillars=8, max_steps=60),
    )
    explorer = deep_policy(hook_environment)
    curriculum(explorer, [(5, 2, 50, 150, 1.0), (10, 8, 80, 300, 0.3)])
    gif(hook_environment, random_policy(hook_environment), "before_learning.gif", 4,
        explore=True)  # fmt: skip
    gif(hook_environment, explorer, "after_learning.gif", 6, keep=success)

    # 2. The variations, each played by a trained policy
    print("2. variations")
    empty_environment = AntGridEnvironment(EmptyGenerator(5, 5, max_steps=50))
    empty_policy = deep_policy(empty_environment)
    train(empty_environment, empty_policy, number_of_iterations=300, print_every=10_000)
    gif(empty_environment, empty_policy, "variation_empty.gif", 6, keep=success)

    pillars_environment = AntGridEnvironment(PillarsGenerator(5, 5, 4, max_steps=50))
    deep = deep_policy(pillars_environment)
    deep_history = train(pillars_environment, deep, number_of_iterations=500,
                         print_every=10_000)  # fmt: skip
    gif(pillars_environment, deep, "variation_pillars.gif", 6, keep=success)

    large_environment = AntGridEnvironment(
        ArenaGenerator(20, 20, number_of_food=3, number_of_pillars=20, max_steps=150),
    )
    gif(large_environment, explorer, "variation_large.gif", 2,
        keep=lambda episode: episode.information["score"] >= 2)  # fmt: skip

    red_ants_environment = AntGridEnvironment(
        ArenaGenerator(7, 7, number_of_food=2, number_of_pillars=2, number_of_red_ants=2,
                       max_steps=60, red_ant_randomness=0.3),  # fmt: skip
    )
    fighter = deep_policy(red_ants_environment)
    curriculum(fighter, [(5, 2, 50, 150, 1.0)])
    train(red_ants_environment, fighter, number_of_iterations=600, epsilon_start=0.5,
          print_every=10_000)  # fmt: skip
    gif(red_ants_environment, fighter, "variation_red_ants.gif", 5, keep=success)
    gif(red_ants_environment, random_policy(red_ants_environment), "antgrid.gif", 4,
        explore=True)  # fmt: skip

    # 3. Episodes of the random policy, and the rewards and returns of an episode
    print("3. episodes, rewards and returns")
    gif(empty_environment, random_policy(empty_environment), "episode.gif", 3,
        explore=True)  # fmt: skip
    gif(
        empty_environment,
        random_policy(empty_environment),
        "rewards_and_returns.gif",
        2,
        explore=True,
        gamma=0.9,
        annotate=annotate_returns,
        keep=lambda episode: success(episode) and 8 <= len(episode) <= 20,
    )

    # 4. What the blue ant sees
    print("4. observation")
    environment = AntGridEnvironment(
        ArenaGenerator(9, 9, number_of_food=2, number_of_pillars=6, number_of_red_ants=2),
    )
    observation, _ = environment.reset(seed=5)
    policy = random_policy(environment)
    policy.action_space.seed(2)
    for _ in range(10):
        observation, *_ = environment.step(policy.act(observation))
    Image.fromarray(square(environment.render())).save(FIGURES / "observation_grid.png")
    view = observation[-1]
    names = {-1: "out", 0: "", 1: "food", 2: "wall", 3: "red", 4: "trail"}
    colors = {-1: "#bbbbbb", 0: "#f3e6cc", 1: "#8fcf7f", 2: "#7a5c45", 3: "#e07060",
              4: "#a9c4f0"}  # fmt: skip
    figure, axis = plt.subplots(figsize=(4.2, 4.2))
    for row in range(view.shape[0]):
        for column in range(view.shape[1]):
            code = int(view[row, column])
            axis.add_patch(plt.Rectangle((column, row), 1, 1, color=colors[code],
                                         ec="white", lw=2))  # fmt: skip
            axis.text(column + 0.5, row + 0.42, str(code), ha="center", va="center",
                      fontsize=13, weight="bold")  # fmt: skip
            axis.text(column + 0.5, row + 0.78, names[code], ha="center", va="center",
                      fontsize=7)  # fmt: skip
    axis.set_xlim(0, view.shape[1])
    axis.set_ylim(view.shape[0], 0)
    axis.set_aspect("equal")
    axis.axis("off")
    figure.tight_layout(pad=0.1)
    figure.savefig(FIGURES / "observation_codes.png", dpi=200)
    plt.close(figure)

    # 5. The values learned by the deep Q policy of the empty 5 x 5 grid
    print("5. value map")
    food = (0, 4)
    values = numpy.full((5, 5), numpy.nan)
    best = {}
    for row in range(5):
        for column in range(5):
            if (row, column) == food:
                continue
            rows = [["."] * 5 for _ in range(5)]
            rows[row][column] = "B"
            rows[food[0]][food[1]] = "F"
            level = Level(["".join(r) for r in rows], dict(DEFAULT_PARAMETERS))
            observation, _ = AntGridEnvironment(level).reset()
            action_values = empty_policy.values(observation)
            values[row, column] = action_values.max()
            best[(row, column)] = int(action_values.argmax())
    figure, axis = plt.subplots(figsize=(4.4, 4.2))
    image = axis.imshow(values, cmap="YlGn")
    for (row, column), action in best.items():
        if action in MOVES:
            row_offset, column_offset = MOVES[action]
            axis.arrow(column - 0.2 * column_offset, row - 0.2 * row_offset,
                       0.3 * column_offset, 0.3 * row_offset, head_width=0.15,
                       color="#2858c8")  # fmt: skip
        axis.text(column, row + 0.35, f"{values[row, column]:.2f}", ha="center",
                  va="center", fontsize=8)  # fmt: skip
    axis.text(food[1], food[0], "★", ha="center", va="center", fontsize=22, color="#2a7a2a")
    axis.set_xticks([])
    axis.set_yticks([])
    figure.colorbar(image, fraction=0.046, label=r"$\max_a \hat q(o, a)$")
    figure.tight_layout(pad=0.1)
    figure.savefig(FIGURES / "value_map.png", dpi=200)
    plt.close(figure)

    # 6. Tabular against deep, with pillars
    print("6. tabular against deep")
    tabular = QTabularPolicy(
        pillars_environment.observation_space,
        pillars_environment.action_space,
    )
    tabular_history = train(pillars_environment, tabular, number_of_iterations=1500,
                            print_every=10_000)  # fmt: skip
    figure, axis = plt.subplots(figsize=(6.5, 3.6))
    for history, label, color in [
        (tabular_history, "Q tabulaire (1500 itérations)", "#c87828"),
        (deep_history, "Q profonde (500 itérations)", "#2858c8"),
    ]:
        rewards = numpy.array(history["mean total reward"])
        window = 20
        smooth = numpy.convolve(rewards, numpy.ones(window) / window, "valid")
        axis.plot(numpy.arange(window - 1, len(rewards)), smooth, color=color, lw=2.5,
                  label=label)  # fmt: skip
    axis.set_xlabel("itération")
    axis.set_ylabel("récompense totale moyenne")
    axis.spines[["top", "right"]].set_visible(False)
    axis.legend(frameon=False)
    figure.tight_layout(pad=0.2)
    figure.savefig(FIGURES / "learning_curves.png", dpi=200)
    plt.close(figure)
    gif(pillars_environment, tabular, "pillars_tabular.gif", 4)
    gif(pillars_environment, deep, "pillars_deep.gif", 6)
    for name, policy in [
        ("random", random_policy(pillars_environment)),
        ("tabular", tabular),
        ("deep", deep),
    ]:
        statistics = evaluate_policy(pillars_environment, policy)
        print(
            f"   {name}: mean total reward {statistics['mean total reward']:+.2f}, "
            f"mean steps {statistics['mean steps']:.1f}",
        )
    print("figures written to", FIGURES)


if __name__ == "__main__":
    main()
