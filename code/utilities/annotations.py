"""Annotation functions for episode videos.

An annotation function receives an Episode and the index t of a frame, and returns the
lines of text written below that frame. Frame 0 is the start of the episode; frame t
(t >= 1) shows the state just after action t, which gave reward r_t and return g_t.
"""

from ant_grid_environment import ACTION_NAMES


def annotate_steps(episode, t):
    """step t / T"""
    return [f"step {t} / {len(episode)}"]


def annotate_rewards(episode, t):
    """step t / T, the action and the reward r_t."""
    if t == 0:
        return annotate_steps(episode, t) + ["start"]
    return [
        f"step {t} / {len(episode)}: {ACTION_NAMES[episode.actions[t - 1]]}",
        f"reward {episode.rewards[t - 1]:+.2f}",
    ]


def annotate_returns(episode, t):
    """step t / T, the action, the reward r_t and the return g_t.

    The return is only known if make_episode was called with a gamma.
    """
    lines = annotate_rewards(episode, t)
    if t > 0 and episode.returns is not None:
        lines[-1] += f"   return {episode.returns[t - 1]:.3f}"
    return lines
