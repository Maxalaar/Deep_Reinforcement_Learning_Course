"""Deep Q policy: q(o, .) is predicted by a convolutional neural network."""
import numpy
import torch
import torch.nn as nn

from .abstract_policy import AbstractPolicy


class QNetwork(nn.Module):
    """Observation of integer codes -> one value per action.

    The observation has shape (height, width), or (frames, height, width) with frame
    stacking. Each code is turned into a one-hot vector (one channel per possible code)
    before the convolutions, since codes are categories, not quantities.
    """

    def __init__(self, observation_shape, lowest_code, highest_code, number_of_actions):
        super().__init__()
        self.lowest_code = lowest_code
        self.number_of_codes = highest_code - lowest_code + 1
        frames = 1 if len(observation_shape) == 2 else observation_shape[0]
        height, width = observation_shape[-2:]
        self.layers = nn.Sequential(
            nn.Conv2d(frames * self.number_of_codes, 32, 3, padding=1), nn.ReLU(),
            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(),
            nn.Flatten(),
            nn.Linear(64 * height * width, 256), nn.ReLU(),
            nn.Linear(256, number_of_actions),
        )

    def forward(self, observation):
        if observation.dim() == 3:  # (batch, height, width) -> (batch, 1, height, width)
            observation = observation.unsqueeze(1)
        batch, frames, height, width = observation.shape
        one_hot = nn.functional.one_hot(observation.long() - self.lowest_code, self.number_of_codes)
        one_hot = one_hot.permute(0, 1, 4, 2, 3).reshape(batch, frames * self.number_of_codes, height, width)
        return self.layers(one_hot.float())


class QDeepPolicy(AbstractPolicy):
    """Supervised regression of q(o, a) towards the observed return g (mean squared error).

    Received examples (o_t, a_t, g_t) are added to a memory of the last `memory_size`
    examples. Each call to learn then performs `gradient_steps` gradient steps on mini-batches
    drawn at random from this memory: without it, the network would only learn from the
    last episode and forget everything else.
    """

    def __init__(self, observation_space, action_space, learning_rate=5e-4, epsilon=0.1,
                 gradient_steps=16, batch_size=64, memory_size=20_000, device=None, seed=None):
        super().__init__(action_space)
        if seed is not None:
            torch.manual_seed(seed)
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.epsilon = epsilon
        self.gradient_steps = gradient_steps
        self.batch_size = batch_size
        self.random_generator = numpy.random.default_rng(seed)
        self.network = QNetwork(observation_space.shape, int(observation_space.low.min()),
                                int(observation_space.high.max()), action_space.n).to(self.device)
        self.optimizer = torch.optim.Adam(self.network.parameters(), lr=learning_rate)
        self.memory_size = memory_size
        self.memory_observations = numpy.zeros((memory_size, *observation_space.shape), observation_space.dtype)
        self.memory_actions = numpy.zeros(memory_size, numpy.int64)
        self.memory_returns = numpy.zeros(memory_size, numpy.float32)
        self.memory_position, self.memory_count = 0, 0

    def values(self, observation):
        with torch.no_grad():
            observation = torch.as_tensor(numpy.asarray(observation), device=self.device)
            return self.network(observation[None])[0].cpu().numpy()

    def act(self, observation):
        if self.random_generator.random() < self.epsilon:
            return int(self.random_generator.integers(self.action_space.n))
        return int(self.values(observation).argmax())

    def learn(self, observations, actions, returns):
        for observation, action, episode_return in zip(observations, actions, returns):
            self.memory_observations[self.memory_position] = observation
            self.memory_actions[self.memory_position] = action
            self.memory_returns[self.memory_position] = episode_return
            self.memory_position = (self.memory_position + 1) % self.memory_size
            self.memory_count = min(self.memory_count + 1, self.memory_size)
        for _ in range(self.gradient_steps):
            batch = self.random_generator.integers(0, self.memory_count, self.batch_size)
            batch_observations = torch.as_tensor(self.memory_observations[batch], device=self.device)
            batch_actions = torch.as_tensor(self.memory_actions[batch], device=self.device)
            batch_returns = torch.as_tensor(self.memory_returns[batch], device=self.device)
            predicted = self.network(batch_observations).gather(1, batch_actions[:, None]).squeeze(1)
            loss = nn.functional.mse_loss(predicted, batch_returns)
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()
