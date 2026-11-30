"""Generate the figures and GIFs of the course slides (written to ../cours/figures/).

The policies and the train function are taken from the correction notebook, so that
the slides show exactly what the tutorial does. Run from any folder (a few minutes):

    python code/make_course_figures.py
"""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy  # noqa: E402
from PIL import Image  # noqa: E402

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
from utilities import (  # noqa: E402
    annotate_returns,
    evaluate_policy,
    make_episode,
    save_video,
)
from utilities.episode import add_captions  # noqa: E402

FIGURES = CODE.parent / "cours" / "figures"
CORRECTION = CODE / "travaux_diriges" / "travaux_diriges_correction.ipynb"
DEFINITIONS = (
    "class RandomPolicy",
    "class QTabularPolicy",
    "def compute_returns",
    "def train(",
    "class QNetwork",
)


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


def gif(environment, policy, name, number_of_episodes=2, explore=True, keep=None,
        annotate=None, gamma=None):  # fmt: skip
    """Save episodes of a policy as a GIF of the figures folder, without captions
    unless an annotation function is given. keep selects the episodes to show."""
    frames, kept = [], 0
    while kept < number_of_episodes:
        episode = make_episode(environment, policy, explore=explore, gamma=gamma, record=True)
        if keep is not None and not keep(episode):
            continue
        kept += 1
        if annotate is None:
            frames += episode.frames
        else:
            captions = [annotate(episode, t) for t in range(len(episode.frames))]
            frames += add_captions(episode.frames, captions)
        frames += [frames[-1]] * 4  # short pause at the end of each episode
    save_video(frames, FIGURES / name)


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    for old in list(FIGURES.glob("*.png")) + list(FIGURES.glob("*.gif")):
        old.unlink()
    notebook = load_notebook_definitions()
    QDeepPolicy, QTabularPolicy = notebook["QDeepPolicy"], notebook["QTabularPolicy"]
    RandomPolicy, train = notebook["RandomPolicy"], notebook["train"]

    def random_policy(environment):
        return RandomPolicy(environment.observation_space, environment.action_space)

    # 1. Before and after learning, on the same 10 x 10 grids with pillars
    print("1. before / after")
    hook_environment = AntGridEnvironment(
        ArenaGenerator(10, 10, number_of_food=1, number_of_pillars=8, max_steps=60),
    )
    trained = QDeepPolicy(hook_environment.observation_space, hook_environment.action_space)
    for size, pillars, maximum_steps, iterations, epsilon_start in [
        (5, 2, 50, 150, 1.0),
        (10, 8, 80, 250, 0.3),
    ]:
        stage = ArenaGenerator(
            size,
            size,
            number_of_food=1,
            number_of_pillars=pillars,
            max_steps=maximum_steps,
        )
        train(
            AntGridEnvironment(stage),
            trained,
            number_of_iterations=iterations,
            epsilon_start=epsilon_start,
            print_every=10_000,
        )
    for seed, name, policy, explore in [
        (11, "before_learning.gif", random_policy(hook_environment), True),
        (11, "after_learning.gif", trained, False),
    ]:
        frames = []
        for episode_seed in range(seed, seed + 3):  # the same three grids for both
            episode = make_episode(
                hook_environment,
                policy,
                seed=episode_seed,
                explore=explore,
                record=True,
            )
            frames += episode.frames + [episode.frames[-1]] * 4  # pause at the end
        save_video(frames, FIGURES / name)

    # 2. The variations used in the tutorial (episodes of the random policy)
    print("2. variations")
    variations = {
        "variation_empty.gif": EmptyGenerator(5, 5, max_steps=30),
        "variation_pillars.gif": PillarsGenerator(5, 5, number_of_pillars=4, max_steps=30),
        "variation_large.gif": ArenaGenerator(20, 20, number_of_food=1, max_steps=60),
        "variation_red_ants.gif": ArenaGenerator(
            7,
            7,
            number_of_food=2,
            number_of_pillars=2,
            number_of_red_ants=2,
            max_steps=40,
            red_ant_randomness=0.0,
        ),
    }
    for name, generator in variations.items():
        environment = AntGridEnvironment(generator)
        gif(environment, random_policy(environment), name, number_of_episodes=1)

    # 3. One episode, and the rewards and returns of an episode that finds the food
    print("3. episode, rewards and returns")
    empty_environment = AntGridEnvironment(EmptyGenerator(5, 5, max_steps=50))
    gif(empty_environment, random_policy(empty_environment), "episode.gif", 2)
    gif(
        empty_environment,
        random_policy(empty_environment),
        "rewards_and_returns.gif",
        1,
        gamma=0.9,
        annotate=annotate_returns,
        keep=lambda episode: episode.information["score"] > 0 and 8 <= len(episode) <= 20,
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
    Image.fromarray(environment.render()).save(FIGURES / "observation_grid.png")
    view = observation[-1]
    names = {-1: "out", 0: "", 1: "food", 2: "wall", 3: "red", 4: "trail"}
    colors = {
        -1: "#bbbbbb",
        0: "#f3e6cc",
        1: "#8fcf7f",
        2: "#7a5c45",
        3: "#e07060",
        4: "#a9c4f0",
    }
    figure, axis = plt.subplots(figsize=(4.2, 4.2))
    for row in range(view.shape[0]):
        for column in range(view.shape[1]):
            code = int(view[row, column])
            axis.add_patch(
                plt.Rectangle((column, row), 1, 1, color=colors[code], ec="white", lw=2),
            )
            axis.text(column + 0.5, row + 0.42, str(code), ha="center", va="center",
                      fontsize=13, weight="bold")  # fmt: skip
            axis.text(column + 0.5, row + 0.78, names[code], ha="center", va="center",
                      fontsize=7)  # fmt: skip
    axis.set_xlim(0, view.shape[1])
    axis.set_ylim(view.shape[0], 0)
    axis.set_aspect("equal")
    axis.axis("off")
    figure.tight_layout()
    figure.savefig(FIGURES / "observation_codes.png", dpi=200)
    plt.close(figure)

    # 5. The values learned by a deep Q policy on an empty 5 x 5 grid
    print("5. value map")
    empty_policy = QDeepPolicy(
        empty_environment.observation_space,
        empty_environment.action_space,
    )
    train(empty_environment, empty_policy, number_of_iterations=300, print_every=10_000)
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
    figure.tight_layout()
    figure.savefig(FIGURES / "value_map.png", dpi=200)
    plt.close(figure)

    # 6. Tabular against deep, with pillars
    print("6. tabular against deep")
    pillars_environment = AntGridEnvironment(PillarsGenerator(5, 5, 4, max_steps=50))
    tabular = QTabularPolicy(
        pillars_environment.observation_space,
        pillars_environment.action_space,
    )
    tabular_history = train(
        pillars_environment,
        tabular,
        number_of_iterations=1500,
        print_every=10_000,
    )
    deep = QDeepPolicy(
        pillars_environment.observation_space,
        pillars_environment.action_space,
    )
    deep_history = train(
        pillars_environment,
        deep,
        number_of_iterations=500,
        print_every=10_000,
    )
    figure, axis = plt.subplots(figsize=(6.5, 3.4))
    for history, label, color in [
        (tabular_history, "Q tabulaire (1500 itérations)", "#c87828"),
        (deep_history, "Q profonde (500 itérations)", "#2858c8"),
    ]:
        rewards = numpy.array(history["mean total reward"])
        window = 20
        smooth = numpy.convolve(rewards, numpy.ones(window) / window, "valid")
        axis.plot(numpy.arange(window - 1, len(rewards)), smooth, color=color, lw=2,
                  label=label)  # fmt: skip
    axis.set_xlabel("itération")
    axis.set_ylabel("récompense totale moyenne")
    axis.spines[["top", "right"]].set_visible(False)
    axis.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(FIGURES / "learning_curves.png", dpi=200)
    plt.close(figure)
    gif(pillars_environment, tabular, "pillars_tabular.gif", 3, explore=False)
    gif(pillars_environment, deep, "pillars_deep.gif", 3, explore=False)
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
