"""Play one episode with the random policy and save it as a video.

Examples (from the code/ directory):
    python play.py
    python play.py --size_x 8 --size_y 6 --seed 4 --text
"""

import argparse

from ant_grid_environment import ACTION_NAMES, AntGridEnvironment, EmptyGenerator
from policy import RandomPolicy
from utilities import make_episode


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--size_x", type=int, default=5, help="number of columns")
    parser.add_argument("--size_y", type=int, default=5, help="number of rows")
    parser.add_argument(
        "--max_steps",
        type=int,
        default=50,
        help="maximum length of an episode",
    )
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument(
        "--video",
        default=None,
        help="video path, .mp4 or .gif (default: videos/<name>.mp4)",
    )
    parser.add_argument(
        "--text",
        action="store_true",
        help="print the grid as text at every step",
    )
    arguments = parser.parse_args()

    environment = AntGridEnvironment(
        EmptyGenerator(
            arguments.size_x,
            arguments.size_y,
            max_steps=arguments.max_steps,
        ),
    )
    policy = RandomPolicy(
        environment.observation_space,
        environment.action_space,
        seed=arguments.seed,
    )
    video_path = (
        arguments.video
        or f"videos/empty_{arguments.size_x}x{arguments.size_y}_policy_random.mp4"
    )

    episode = make_episode(
        environment,
        policy,
        seed=arguments.seed,
        video_path=video_path,
    )

    if arguments.text:  # replay the same episode as text
        environment.reset(seed=arguments.seed)
        print(environment.render_text(), "\n")
        for step, action in enumerate(episode.actions, 1):
            _, reward, *_ = environment.step(action)
            print(f"step {step:3d} | {ACTION_NAMES[action]:12s} | reward {reward:+.1f}")
            print(environment.render_text(), "\n")
    information = episode.information
    end = (
        "death"
        if information["dead"]
        else "all food eaten"
        if information["food_left"] == 0
        else "time limit"
    )
    print(
        f"End ({end}) after {len(episode)} steps: food {information['score']}, "
        f"total reward {episode.total_reward():+.2f}",
    )
    print(f"Video: {video_path}")


if __name__ == "__main__":
    main()
