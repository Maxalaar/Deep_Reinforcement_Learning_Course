"""Tabular Q policy: one table entry per (observation, action) pair."""

import numpy

from .abstract_policy import AbstractPolicy


class QTabularPolicy(AbstractPolicy):
    """q(o, a) is stored in a dictionary: observation -> vector of |A| values.

    Monte-Carlo update: q(o, a) <- q(o, a) + learning_rate * (g - q(o, a)).
    Only works when the number of distinct observations stays small.
    """

    def __init__(
        self,
        observation_space,
        action_space,
        learning_rate=0.1,
        epsilon=0.1,
        initial_value=0.0,
        seed=None,
    ):
        super().__init__(action_space)
        self.learning_rate = learning_rate
        self.epsilon = epsilon
        self.initial_value = initial_value
        self.table = {}
        self.random_generator = numpy.random.default_rng(seed)

    def _key(self, observation):
        return numpy.asarray(observation).tobytes()

    def values(self, observation):
        key = self._key(observation)
        if key not in self.table:
            self.table[key] = numpy.full(
                self.action_space.n,
                self.initial_value,
                numpy.float64,
            )
        return self.table[key]

    def act(self, observation, deterministic=False):
        # exploration (only when not deterministic)
        if not deterministic and self.random_generator.random() < self.epsilon:
            return int(self.random_generator.integers(self.action_space.n))
        # exploitation: one of the best actions
        # (ties, for example before training, are broken at random)
        values = self.values(observation)
        best_actions = numpy.flatnonzero(values == values.max())
        return int(self.random_generator.choice(best_actions))

    def learn(self, observations, actions, returns):
        for observation, action, episode_return in zip(observations, actions, returns):
            values = self.values(observation)
            values[action] += self.learning_rate * (episode_return - values[action])
