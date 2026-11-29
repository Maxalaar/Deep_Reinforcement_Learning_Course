"""Monte-Carlo learning of a Q policy (no bootstrapping).

Repeat:
  1. collect: play an episode with the policy (epsilon-greedy);
  2. compute the returns g_t = r_t + gamma * g_{t+1}, from the end;
  3. learn: policy.learn(observations, actions, returns).
Then evaluate the policy without exploration and save a video.

Examples (from the code/ directory):
    python train.py ant_grid_environment/levels/level_1_first_food.txt --policy q_tabular
    python train.py ant_grid_environment/levels/level_1_first_food.txt --policy q_deep --episodes 600
"""
import argparse
import time
from pathlib import Path

import numpy

from ant_grid_environment import AntGridEnvironment
from policy import POLICIES
from utilities import make_episode
from utilities.level_source import GENERATORS, make_level_source


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("level", nargs="?", default=None, help="level file")
    parser.add_argument("--generator", choices=GENERATORS, default=None)
    parser.add_argument("--policy", choices=sorted(POLICIES), default="q_tabular")
    parser.add_argument("--episodes", type=int, default=2000)
    parser.add_argument("--gamma", type=float, default=0.95)
    parser.add_argument("--epsilon_start", type=float, default=1.0)
    parser.add_argument("--epsilon_end", type=float, default=0.05)
    parser.add_argument("--seed", type=int, default=0)
    arguments = parser.parse_args()

    environment = AntGridEnvironment(make_level_source(arguments.level, arguments.generator))
    policy = POLICIES[arguments.policy](environment.observation_space, environment.action_space, seed=arguments.seed)
    scores, start_time = [], time.time()
    decay_episodes = max(1, int(0.6 * arguments.episodes))
    for episode_index in range(arguments.episodes):
        # epsilon decreases linearly, then stays constant
        progress = min(1.0, episode_index / decay_episodes)
        policy.epsilon = arguments.epsilon_start + progress * (arguments.epsilon_end - arguments.epsilon_start)
        episode = make_episode(environment, policy, seed=arguments.seed + episode_index)
        policy.learn(episode.observations, episode.actions, episode.returns(arguments.gamma))
        scores.append(episode.information["score"])
        if (episode_index + 1) % max(1, arguments.episodes // 10) == 0:
            print(f"episode {episode_index + 1:6d} | epsilon {policy.epsilon:.2f} | "
                  f"mean food (last 100) {numpy.mean(scores[-100:]):5.2f} | {time.time() - start_time:4.0f} s")

    policy.epsilon = 0.0
    evaluation = [make_episode(environment, policy, seed=100_000 + i).information["score"] for i in range(20)]
    print(f"Evaluation without exploration (20 episodes): mean food {numpy.mean(evaluation):.2f}")
    name = Path(arguments.level).stem if arguments.level else f"generator_{arguments.generator}"
    video_path = f"videos/{name}_policy_{arguments.policy}.mp4"
    make_episode(environment, policy, seed=100_000, video_path=video_path)
    print(f"Video: {video_path}")


if __name__ == "__main__":
    main()
