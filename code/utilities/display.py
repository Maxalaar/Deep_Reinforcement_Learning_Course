"""Display helpers for the notebooks: tables, levels, triplets and learning curves."""

import matplotlib.pyplot as plt


class ResultsTable:
    """Table comparing policies: add one row per evaluation, then display it.

    results = ResultsTable()
    results.add("empty grid", "random", evaluate_policy(environment, policy))
    results.display()
    """

    COLUMNS = [
        ("mean total reward", "mean total reward", "{:+.2f}"),
        ("caught", "death rate", "{:.0%}"),
        ("mean steps", "mean steps", "{:.1f}"),
        ("observations in the table", "observations in the table", "{}"),
        ("observations never seen in training", "observations never seen", "{}"),
    ]

    def __init__(self):
        self.rows = []

    def add(self, environment, policy, statistics):
        """Add a row: a description of the environment and of the policy, and the
        statistics returned by evaluate_policy."""
        self.rows.append((environment, policy, statistics))

    def display(self):
        from IPython.display import Markdown, display

        # only keep the columns that at least one row has ("caught": only if the blue
        # ant was caught at least once, that is with red ants)
        columns = [
            column
            for column in self.COLUMNS
            if any(statistics.get(column[1]) for _, _, statistics in self.rows)
        ]
        lines = [
            "| environment | policy | " + " | ".join(c[0] for c in columns) + " |",
            "|---|---|" + "---|" * len(columns),
        ]
        for environment, policy, statistics in self.rows:
            cells = [
                form.format(statistics[key]) if key in statistics else "-"
                for _, key, form in columns
            ]
            lines.append(f"| {environment} | {policy} | " + " | ".join(cells) + " |")
        display(Markdown("\n".join(lines)))


def show_levels(generators, cell_size=24):
    """Draw one random level of each generator (or several of the same generator)."""
    from ant_grid_environment import AntGridEnvironment

    figure, axes = plt.subplots(1, len(generators), figsize=(4 * len(generators), 4))
    for axis, generator in zip(axes, generators):
        environment = AntGridEnvironment(generator)
        environment.reset()
        axis.imshow(environment.render(cell_size=cell_size))
        axis.axis("off")
    plt.tight_layout()
    plt.show()


def print_triplets(episode):
    """Print the step, action, reward and return of every step of an episode, then
    its last observation."""
    from ant_grid_environment import ACTION_NAMES

    print(f"{'t':>3} | {'action':12s} | {'reward':>6} | {'return':>6}")
    for t, (action, reward, episode_return) in enumerate(
        zip(episode.actions, episode.rewards, episode.returns),
        1,
    ):
        print(
            f"{t:3d} | {ACTION_NAMES[action]:12s} "
            f"| {reward:+6.2f} | {episode_return:6.3f}",
        )
    print(
        "\nLast observation (most recent view; "
        "-1 outside, 0 empty, 1 food, 2 wall, 3 red ant, 4 already visited):",
    )
    print(episode.observations[-1][-1])


def plot_history(history, title=None):
    """Learning curves returned by train: mean steps and mean total reward."""
    figure, axes = plt.subplots(1, 2, figsize=(10, 3.5))
    axes[0].plot(history["mean steps"])
    axes[0].set_xlabel("iteration")
    axes[0].set_ylabel("mean steps per episode")
    axes[1].plot(history["mean total reward"])
    axes[1].set_xlabel("iteration")
    axes[1].set_ylabel("mean total reward per episode")
    if title:
        figure.suptitle(title)
    plt.tight_layout()
    plt.show()
