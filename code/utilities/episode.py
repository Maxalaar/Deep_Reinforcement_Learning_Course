"""Play episodes: an environment and a policy produce a trajectory."""

from dataclasses import dataclass, field
from pathlib import Path

import numpy

from .annotations import annotate_steps


@dataclass
class Episode:
    """Trajectory of one episode: o_t, a_t, r_t for t = 1..T, and final information.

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


def make_episode(
    environment,
    policy,
    deterministic=False,
    seed=None,
    gamma=None,
    video_path=None,
    annotate=annotate_steps,
    frames_per_second=6,
    record=False,
):
    """Play one episode of `policy` in `environment` and return it as an Episode.

    deterministic: passed to policy.act (True: no exploration).
    gamma: if given, episode.returns holds the discounted return g_t of every step,
        so that episode.observations, episode.actions and episode.returns give the
        triplets (o_t, a_t, g_t).
    video_path: if given (.mp4 or .gif), the episode is rendered and saved as a video.
    annotate: function (episode, t) -> lines of text written below frame t of the video
        (see annotations.py); None for no caption.
    record: keep the rendered frames in episode.frames even without a video
        (used by make_episodes).
    """
    record = record or video_path is not None
    observation, information = environment.reset(seed=seed)
    episode = Episode()
    if record:
        episode.frames.append(environment.render())
    finished = False
    while not finished:
        action = policy.act(observation, deterministic=deterministic)
        next_observation, reward, terminated, truncated, information = environment.step(
            action,
        )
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
    if video_path is not None:
        captions = [
            annotate(episode, t) if annotate else [] for t in range(len(episode.frames))
        ]
        save_video(
            add_captions(episode.frames, captions),
            video_path,
            frames_per_second,
        )
    return episode


def make_episodes(
    environment,
    policy,
    number_of_episodes,
    deterministic=False,
    gamma=None,
    video_path=None,
    annotate=annotate_steps,
    frames_per_second=6,
    keep=None,
    maximum_attempts=10_000,
):
    """Play `number_of_episodes` episodes with make_episode and return them as a list.

    If `video_path` is given, all the episodes are put one after the other in a single
    video. Every frame shows "episode k / N", followed by the lines returned by
    `annotate(episode, t)`.

    keep: optional function episode -> bool. Episodes for which it returns False are
        discarded and replayed, until `number_of_episodes` episodes are kept (at most
        `maximum_attempts` episodes are played).
    """
    record = video_path is not None
    episodes = []
    for _ in range(maximum_attempts):
        episode = make_episode(
            environment,
            policy,
            deterministic=deterministic,
            gamma=gamma,
            record=record,
        )
        if keep is None or keep(episode):
            episodes.append(episode)
        if len(episodes) == number_of_episodes:
            break
    else:
        raise RuntimeError(
            f"only {len(episodes)} episodes kept after {maximum_attempts} attempts",
        )
    if record:
        frames, captions = [], []
        for index, episode in enumerate(episodes, 1):
            for t, frame in enumerate(episode.frames):
                frames.append(frame)
                captions.append(
                    [f"episode {index} / {number_of_episodes}"]
                    + (annotate(episode, t) if annotate else []),
                )
        save_video(add_captions(frames, captions), video_path, frames_per_second)
    return episodes


def add_captions(frames, captions):
    """Write each list of lines below its frame.

    All images get the same caption height.
    """
    from PIL import Image, ImageDraw, ImageFont

    number_of_lines = max((len(lines) for lines in captions), default=0)
    if number_of_lines == 0:
        return frames
    width = frames[0].shape[1]
    font_size = max(11, min(16, width // 18))
    try:
        font = ImageFont.load_default(size=font_size)
    except TypeError:  # old Pillow: fixed-size default font
        font = ImageFont.load_default()
    caption_height = number_of_lines * (font_size + 3) + 10
    caption_height += (
        -(frames[0].shape[0] + caption_height) % 8
    )  # video codecs want sizes divisible by 8
    captioned = []
    for frame, lines in zip(frames, captions):
        image = Image.new(
            "RGB",
            (width, frame.shape[0] + caption_height),
            (255, 255, 255),
        )
        image.paste(Image.fromarray(frame), (0, 0))
        draw = ImageDraw.Draw(image)
        for index, line in enumerate(lines):
            draw.text(
                (6, frame.shape[0] + 5 + index * (font_size + 3)),
                line,
                fill=(30, 30, 30),
                font=font,
            )
        captioned.append(numpy.asarray(image))
    return captioned


def save_video(frames, path, frames_per_second=6):
    """Save a list of RGB images as a video.

    The format follows the extension of the path (.mp4 or .gif).
    """
    import imageio.v2 as imageio

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".gif":
        imageio.mimsave(path, frames, duration=1000 / frames_per_second, loop=0)
    else:
        imageio.mimsave(path, frames, fps=frames_per_second, macro_block_size=8)
