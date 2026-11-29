"""Play episodes: an environment and a policy produce a trajectory."""
from dataclasses import dataclass, field
from pathlib import Path

import numpy


@dataclass
class Episode:
    """Trajectory of one episode: o_t, a_t, r_t for t = 1..T, plus the final information.

    `returns` holds the return g_t of every step (reward obtained from step t until the
    end of the episode, discounted by gamma). It is filled when make_episode is called
    with a gamma; the triplets (o_t, a_t, g_t) are what a policy learns from.
    """
    observations: list = field(default_factory=list)
    actions: list = field(default_factory=list)
    rewards: list = field(default_factory=list)
    returns: numpy.ndarray = None
    information: dict = field(default_factory=dict)
    terminated: bool = False
    frames: list = field(default_factory=list)

    def __len__(self):
        return len(self.actions)

    def total_reward(self):
        return float(sum(self.rewards))

    def compute_returns(self, gamma):
        """Discounted returns g_t = r_t + gamma * g_{t+1}, with g_{T+1} = 0."""
        returns = numpy.zeros(len(self.rewards), numpy.float32)
        following = 0.0
        for t in reversed(range(len(self.rewards))):
            following = self.rewards[t] + gamma * following
            returns[t] = following
        return returns


def make_episode(environment, policy, seed=None, video_path=None, frames_per_second=6, gamma=None, annotate=False):
    """Play one episode of `policy` in `environment` and return it as an Episode.

    If `video_path` is given (.mp4 or .gif), the episode is also rendered and saved as a video.
    If `gamma` is given, episode.returns holds the discounted return g_t of every step, so that
    episode.observations, episode.actions and episode.returns give the triplets (o_t, a_t, g_t).
    If `annotate` is true, every frame of the video shows the step, the action, the reward
    and (when gamma is given) the return.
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
    if gamma is not None:
        episode.returns = episode.compute_returns(gamma)
    if record:
        frames = annotate_frames(episode, environment) if annotate else episode.frames
        save_video(frames, video_path, frames_per_second)
    return episode


def annotate_frames(episode, environment):
    """Frames with a caption below each image: frame 0 is the start, frame t follows action t."""
    from PIL import Image, ImageDraw, ImageFont
    action_names = getattr(environment.unwrapped, "action_names", None)
    if action_names is None:
        from ant_grid_environment import ACTION_NAMES as action_names
    width = episode.frames[0].shape[1]
    font_size = max(11, min(16, width // 18))
    try:
        font = ImageFont.load_default(size=font_size)
    except TypeError:  # old Pillow: fixed-size default font
        font = ImageFont.load_default()
    caption_height = 2 * font_size + 14
    annotated = []
    for t, frame in enumerate(episode.frames):
        if t == 0:
            lines = ["step 0: start", ""]
        else:
            lines = [f"step {t}: {action_names[episode.actions[t - 1]]}",
                     f"reward {episode.rewards[t - 1]:+.2f}"]
            if episode.returns is not None:
                lines[1] += f"   return {episode.returns[t - 1]:.3f}"
        image = Image.new("RGB", (width, frame.shape[0] + caption_height), (255, 255, 255))
        image.paste(Image.fromarray(frame), (0, 0))
        draw = ImageDraw.Draw(image)
        for index, line in enumerate(lines):
            draw.text((6, frame.shape[0] + 5 + index * (font_size + 3)), line, fill=(30, 30, 30), font=font)
        annotated.append(numpy.asarray(image))
    return annotated


def save_video(frames, path, frames_per_second=6):
    """Save a list of RGB images as a video; the format follows the extension (.mp4 or .gif)."""
    import imageio.v2 as imageio
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".gif":
        imageio.mimsave(path, frames, duration=1000 / frames_per_second, loop=0)
    else:
        imageio.mimsave(path, frames, fps=frames_per_second, macro_block_size=8)
