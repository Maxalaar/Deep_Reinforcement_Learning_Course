"""Play one episode with the random policy and save it as a video.

Examples (from the code/ directory):
    python play.py ant_grid_environment/levels/level_3_one_red_ant.txt
    python play.py ant_grid_environment/levels/level_5_corridor.txt --seed 4 --text
    python play.py ant_grid_environment/levels/level_2_walls.txt --generator random_start
    python play.py --generator random_grid --video videos/random_grid.gif
"""
import argparse
from pathlib import Path

from ant_grid_environment import ACTION_NAMES, AntGridEnvironment
from policy import RandomPolicy
from utilities import make_episode
from utilities.level_source import GENERATORS, make_level_source


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("level", nargs="?", default=None, help="level file")
    parser.add_argument("--generator", choices=GENERATORS, default=None)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--video", default=None, help="video path, .mp4 or .gif (default: videos/<name>.mp4)")
    parser.add_argument("--text", action="store_true", help="print the grid as text at every step")
    arguments = parser.parse_args()

    environment = AntGridEnvironment(make_level_source(arguments.level, arguments.generator))
    policy = RandomPolicy(environment.observation_space, environment.action_space, seed=arguments.seed)
    parts = [Path(arguments.level).stem] if arguments.level else []
    if arguments.generator:
        parts.append(f"generator_{arguments.generator}")
    video_path = arguments.video or f"videos/{'_'.join(parts)}_policy_random.mp4"

    episode = make_episode(environment, policy, seed=arguments.seed, video_path=video_path)

    if arguments.text:  # replay the same episode as text
        environment.reset(seed=arguments.seed)
        print(environment.render_text(), "\n")
        for step, action in enumerate(episode.actions, 1):
            _, reward, *_ = environment.step(action)
            print(f"step {step:3d} | {ACTION_NAMES[action]:5s} | reward {reward:+.1f}")
            print(environment.render_text(), "\n")
    end = "death" if episode.terminated else "time limit"
    print(f"End ({end}) after {len(episode)} steps: food {episode.information['score']}, "
          f"health {episode.information['health']}, total reward {episode.total_reward():+.2f}")
    print(f"Video: {video_path}")


if __name__ == "__main__":
    main()
