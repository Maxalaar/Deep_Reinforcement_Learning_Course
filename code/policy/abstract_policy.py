"""Interface shared by all policies."""

import pickle
from abc import ABC, abstractmethod
from pathlib import Path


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

    save(path) and load(path)
        Write the whole policy (parameters and everything it has learned) to a file,
        and read it back, for example to continue training it later or on another
        environment.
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

    def save(self, path):
        """Write the policy to the file `path` (folders are created if needed)."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("wb") as file:
            pickle.dump(self, file)

    @classmethod
    def load(cls, path):
        """Read a policy written by save.

        Called on a subclass (for example QDeepPolicy.load(path)), it also checks that
        the file contains a policy of that class.
        """
        with Path(path).open("rb") as file:
            policy = pickle.load(file)
        if not isinstance(policy, cls):
            raise TypeError(
                f"{path} contains a {type(policy).__name__}, not a {cls.__name__}",
            )
        return policy
