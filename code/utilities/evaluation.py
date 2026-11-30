"""Statistics of a policy over many episodes."""

import numpy

from .episode import make_episode


def evaluate_policy(environment, policy, number_of_episodes=1000, deterministic=True):
    """Play `number_of_episodes` episodes and return their statistics as a dictionary.
    By default the policy is deterministic: it does not explore.

    Each episode ends in one of three ways: all the food is eaten (success), the blue
    ant dies, or the time limit is reached. For a tabular policy, the statistics also
    give the size of its table and the number of observations met for the first time
    during the evaluation (never seen in training).
    """
    table = getattr(policy, "table", None)
    table_size = len(table) if table is not None else None
    lengths, total_rewards, food, successes, deaths = [], [], [], [], []
    for _ in range(number_of_episodes):
        episode = make_episode(environment, policy, deterministic=deterministic)
        lengths.append(len(episode))
        total_rewards.append(episode.total_reward())
        food.append(episode.information["score"])
        successes.append(episode.information["food_left"] == 0)
        deaths.append(episode.information["dead"])
    lengths, total_rewards = numpy.array(lengths), numpy.array(total_rewards)
    statistics = {
        "episodes": number_of_episodes,
        "mean steps": lengths.mean(),
        "standard deviation of steps": lengths.std(),
        "mean total reward": total_rewards.mean(),
        "standard deviation of total reward": total_rewards.std(),
        "mean food eaten": numpy.mean(food),
        "success rate (all food eaten)": numpy.mean(successes),
        "death rate": numpy.mean(deaths),
        "time limit rate": 1 - numpy.mean(successes) - numpy.mean(deaths),
        "lengths": lengths,
        "total rewards": total_rewards,
    }
    if table is not None:
        statistics["observations in the table"] = table_size
        statistics["observations never seen"] = len(table) - table_size
    return statistics


def print_statistics(statistics):
    """Print the main statistics returned by evaluate_policy."""
    names = [
        "episodes",
        "mean total reward",
        "standard deviation of total reward",
        "mean steps",
        "standard deviation of steps",
        "death rate",
    ]
    for name in names:
        value = statistics[name]
        if isinstance(value, int):
            print(f"{name:36s} {value:10d}")
        else:
            print(f"{name:36s} {value:10.3f}")


def plot_statistics(statistics, title=None):
    """Histograms of the number of steps and of the total reward of the episodes."""
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(1, 2, figsize=(10, 3.5))
    axes[0].hist(statistics["lengths"], bins=25)
    axes[0].set_xlabel("number of steps")
    axes[0].set_ylabel("number of episodes")
    axes[1].hist(statistics["total rewards"], bins=25)
    axes[1].set_xlabel("total reward")
    if title:
        figure.suptitle(title)
    plt.tight_layout()
    plt.show()
