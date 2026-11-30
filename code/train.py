"""Monte-Carlo learning of a Q policy (no bootstrapping).

Repeat:
  1. collect: play an episode with the policy (epsilon-greedy);
  2. compute the returns g_t = r_t + gamma * g_{t+1}, from the end;
  3. learn: policy.learn(observations, actions, returns).
Then evaluate the policy without exploration and save a video.

Examples (from the code/ directory):
    python train.py --policy q_tabular
    python train.py --policy q_deep --episodes 600
"""

import argparse
import time

import numpy

from ant_grid_environment import AntGridEnvironment, EmptyGenerator
from policy import POLICIES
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
    parser.add_argument("--policy", choices=sorted(POLICIES), default="q_tabular")
    parser.add_argument("--episodes", type=int, default=2000)
    parser.add_argument("--gamma", type=float, default=0.95)
    parser.add_argument("--epsilon_start", type=float, default=1.0)
    parser.add_argument("--epsilon_end", type=float, default=0.05)
    parser.add_argument("--seed", type=int, default=0)
    arguments = parser.parse_args()

    environment = AntGridEnvironment(
        EmptyGenerator(
            arguments.size_x,
            arguments.size_y,
            max_steps=arguments.max_steps,
        ),
    )
    policy = POLICIES[arguments.policy](
        environment.observation_space,
        environment.action_space,
        seed=arguments.seed,
    )
    scores, lengths, start_time = [], [], time.time()
    decay_episodes = max(1, int(0.6 * arguments.episodes))
    for episode_index in range(arguments.episodes):
        # epsilon decreases linearly, then stays constant
        progress = min(1.0, episode_index / decay_episodes)
        policy.epsilon = arguments.epsilon_start + progress * (
            arguments.epsilon_end - arguments.epsilon_start
        )
        episode = make_episode(
            environment,
            policy,
            seed=arguments.seed + episode_index,
            gamma=arguments.gamma,
        )
        policy.learn(episode.observations, episode.actions, episode.returns)
        scores.append(episode.information["score"])
        lengths.append(len(episode))
        if (episode_index + 1) % max(1, arguments.episodes // 10) == 0:
            print(
                f"episode {episode_index + 1:6d} | epsilon {policy.epsilon:.2f} | "
                f"mean food (last 100) {numpy.mean(scores[-100:]):5.2f} | "
                f"mean steps {numpy.mean(lengths[-100:]):5.1f} | "
                f"{time.time() - start_time:4.0f} s",
            )

    evaluation = [
        make_episode(environment, policy, deterministic=True, seed=100_000 + i)
        for i in range(20)
    ]
    print(
        f"Evaluation without exploration (20 episodes): "
        f"mean food {numpy.mean([e.information['score'] for e in evaluation]):.2f}, "
        f"mean steps {numpy.mean([len(episode) for episode in evaluation]):.1f}",
    )
    grid_size = f"{arguments.size_x}x{arguments.size_y}"
    video_path = f"videos/empty_{grid_size}_policy_{arguments.policy}.mp4"
    make_episode(
        environment,
        policy,
        deterministic=True,
        seed=100_000,
        video_path=video_path,
    )
    print(f"Video: {video_path}")


if __name__ == "__main__":
    main()
