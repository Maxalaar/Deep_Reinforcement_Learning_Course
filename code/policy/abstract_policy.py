"""Interface shared by all policies."""

from abc import ABC, abstractmethod


class AbstractPolicy(ABC):
    """A policy maps an observation to an action, and can learn from experience.

    act(observation, deterministic=False) -> action
        Choose an action.
        - deterministic=False (during training): learning policies explore with
          epsilon-greedy; with probability `epsilon`, the action is drawn at random.
        - deterministic=True (to evaluate or watch a policy): they never explore and
          always choose one of the actions they consider best.

    learn(observations, actions, returns)
        Monte-Carlo learning, without bootstrapping. For every step t of an episode,
        the policy learns that, in observation o_t, action a_t led to the observed
        return g_t: it moves its estimate q(o_t, a_t) towards g_t.
    """

    epsilon = 0.0

    def __init__(self, action_space):
        self.action_space = action_space

    @abstractmethod
    def act(self, observation, deterministic=False): ...

    def learn(self, observations, actions, returns):
        """By default, a policy learns nothing."""

    def __call__(self, observation):
        return self.act(observation)
