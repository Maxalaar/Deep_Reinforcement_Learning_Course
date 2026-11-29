"""Deep Q policy: q(o, .) is predicted by a convolutional neural network."""

import numpy
import torch
from torch import nn

from .abstract_policy import AbstractPolicy


class QNetwork(nn.Module):
    """Observation of integer codes -> one value per action.

    Each code of the observation is turned into a one-hot vector (codes are categories,
    not quantities), everything is flattened, then goes through a small fully connected
    network with `hidden_sizes` neurons per hidden layer.
    """

    def __init__(
        self,
        observation_shape,
        lowest_code,
        highest_code,
        number_of_actions,
        hidden_sizes=(32, 32),
    ):
        super().__init__()
        self.lowest_code = lowest_code
        self.number_of_codes = highest_code - lowest_code + 1
        size = self.number_of_codes
        for dimension in observation_shape:
            size *= dimension
        layers = []
        for hidden_size in hidden_sizes:
            layers += [nn.Linear(size, hidden_size), nn.ReLU()]
            size = hidden_size
        layers.append(nn.Linear(size, number_of_actions))
        self.layers = nn.Sequential(*layers)

    def forward(self, observation):
        one_hot = nn.functional.one_hot(
            observation.long() - self.lowest_code,
            self.number_of_codes,
        )
        return self.layers(one_hot.flatten(start_dim=1).float())


class QDeepPolicy(AbstractPolicy):
    """Supervised regression of q(o, a) towards the observed return g.

    The loss is the mean squared error. Received examples (o_t, a_t, g_t) are added to
    a memory of the last `memory_size` examples. Each call to learn then performs
    `gradient_steps` gradient steps on mini-batches drawn at random from this memory:
    without it, the network would only learn from the last iteration and forget
    everything else.
    """

    def __init__(
        self,
        observation_space,
        action_space,
        hidden_sizes=(32, 32),
        learning_rate=1e-3,
        epsilon=0.1,
        gradient_steps=16,
        batch_size=64,
        memory_size=20_000,
        device="cpu",
        seed=None,
    ):
        super().__init__(action_space)
        if seed is not None:
            torch.manual_seed(seed)
        self.device = device  # a small network is faster on the CPU than on a GPU
        self.epsilon = epsilon
        self.gradient_steps = gradient_steps
        self.batch_size = batch_size
        self.random_generator = numpy.random.default_rng(seed)
        self.network = QNetwork(
            observation_space.shape,
            int(observation_space.low.min()),
            int(observation_space.high.max()),
            action_space.n,
            hidden_sizes,
        ).to(self.device)
        self.optimizer = torch.optim.Adam(self.network.parameters(), lr=learning_rate)
        self.memory_size = memory_size
        self.memory_observations = numpy.zeros(
            (memory_size, *observation_space.shape),
            observation_space.dtype,
        )
        self.memory_actions = numpy.zeros(memory_size, numpy.int64)
        self.memory_returns = numpy.zeros(memory_size, numpy.float32)
        self.memory_position, self.memory_count = 0, 0

    def values(self, observation):
        with torch.no_grad():
            observation = torch.as_tensor(
                numpy.asarray(observation),
                device=self.device,
            )
            return self.network(observation[None])[0].cpu().numpy()

    def act(self, observation, deterministic=False):
        # exploration (only when not deterministic)
        if not deterministic and self.random_generator.random() < self.epsilon:
            return int(self.random_generator.integers(self.action_space.n))
        # exploitation: the action of highest value
        return int(self.values(observation).argmax())

    def learn(self, observations, actions, returns):
        for observation, action, episode_return in zip(observations, actions, returns):
            self.memory_observations[self.memory_position] = observation
            self.memory_actions[self.memory_position] = action
            self.memory_returns[self.memory_position] = episode_return
            self.memory_position = (self.memory_position + 1) % self.memory_size
            self.memory_count = min(self.memory_count + 1, self.memory_size)
        for _ in range(self.gradient_steps):
            batch = self.random_generator.integers(
                0,
                self.memory_count,
                self.batch_size,
            )
            batch_observations = torch.as_tensor(
                self.memory_observations[batch],
                device=self.device,
            )
            batch_actions = torch.as_tensor(
                self.memory_actions[batch],
                device=self.device,
            )
            batch_returns = torch.as_tensor(
                self.memory_returns[batch],
                device=self.device,
            )
            predicted = (
                self.network(batch_observations)
                .gather(1, batch_actions[:, None])
                .squeeze(1)
            )
            loss = nn.functional.mse_loss(predicted, batch_returns)
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()
