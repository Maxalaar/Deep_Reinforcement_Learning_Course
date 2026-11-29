"""Play episodes: an environment and a policy produce a trajectory."""
from dataclasses import dataclass, field
from pathlib import Path

import numpy


@dataclass
class Episode:
    """Trajectory of one episode: o_t, a_t, r_t for t = 1..T, plus the final information."""
    observations: list = field(default_factory=list)
    actions: list = field(default_factory=list)
    rewards: list = field(default_factory=list)
    information: dict = field(default_factory=dict)
    terminated: bool = False
    frames: list = field(default_factory=list)

    def __len__(self):
        return len(self.actions)

    def total_reward(self):
        return float(sum(self.rewards))

    def returns(self, gamma):
        """Discounted returns g_t = r_t + gamma * g_{t+1}, with g_{T+1} = 0."""
        returns = numpy.zeros(len(self.rewards), numpy.float32)
        following = 0.0
        for t in reversed(range(len(self.rewards))):
            following = self.rewards[t] + gamma * following
            returns[t] = following
        return returns


def make_episode(environment, policy, seed=None, video_path=None, frames_per_second=6):
    """Play one episode of `policy` in `environment` and return it as an Episode.

    If `video_path` is given (.mp4 or .gif), the episode is also rendered and saved as a video.
    """
    record = video_path is not None
    observation, information = environment.reset(seed=seed)
    episode = Episode()
    if record:
        episode.frames.append(environment.render())
    finished = False
    while not finished:
        action = policy.act(observation)
        next_observation, reward, terminated, truncated, information = environment.step(action)
        episode.observations.append(observation)
        episode.actions.append(action)
        episode.rewards.append(reward)
        if record:
            episode.frames.append(environment.render())
        observation = next_observation
        finished = terminated or truncated
    episode.information = information
    episode.terminated = terminated
    if record:
        save_video(episode.frames, video_path, frames_per_second)
    return episode


def save_video(frames, path, frames_per_second=6):
    """Save a list of RGB images as a video; the format follows the extension (.mp4 or .gif)."""
    import imageio.v2 as imageio
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".gif":
        imageio.mimsave(path, frames, duration=1000 / frames_per_second, loop=0)
    else:
        imageio.mimsave(path, frames, fps=frames_per_second, macro_block_size=8)
