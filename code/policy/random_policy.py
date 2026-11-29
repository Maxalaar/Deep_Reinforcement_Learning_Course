"""Random policy: the minimal baseline, learns nothing."""

from .abstract_policy import AbstractPolicy


class RandomPolicy(AbstractPolicy):
    """Choose an action uniformly at random, ignoring the observation."""

    def __init__(self, observation_space, action_space, seed=None):
        super().__init__(action_space)
        self.action_space.seed(seed)

    def act(self, observation, deterministic=False):
        # a random policy is random by definition: `deterministic` has no effect
        return int(self.action_space.sample())
