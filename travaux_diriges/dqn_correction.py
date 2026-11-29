"""DQN (Mnih et al., 2015) sur AntGrid : correction.

Usage : python dqn_correction.py --level 1 --steps 30000
"""

import argparse
import random
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from ant_grid import make_env, save_gif


class QNetwork(nn.Module):
    """Petit CNN : (k*C, n, n) -> Q(s, .) de dimension |A|."""

    def __init__(self, in_channels, size, n_actions):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(in_channels, 32, 3, padding=1), nn.ReLU(),
            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(),
        )
        self.head = nn.Sequential(
            nn.Flatten(), nn.Linear(64 * size * size, 256), nn.ReLU(),
            nn.Linear(256, n_actions),
        )

    def forward(self, x):
        return self.head(self.conv(x))


class ReplayBuffer:
    def __init__(self, capacity, obs_shape):
        self.obs = np.zeros((capacity, *obs_shape), np.float32)
        self.next_obs = np.zeros((capacity, *obs_shape), np.float32)
        self.actions = np.zeros(capacity, np.int64)
        self.rewards = np.zeros(capacity, np.float32)
        self.dones = np.zeros(capacity, np.float32)
        self.capacity, self.i, self.full = capacity, 0, False

    def add(self, o, a, r, o2, d):
        self.obs[self.i], self.actions[self.i], self.rewards[self.i] = o, a, r
        self.next_obs[self.i], self.dones[self.i] = o2, d
        self.i = (self.i + 1) % self.capacity
        self.full |= self.i == 0

    def __len__(self):
        return self.capacity if self.full else self.i

    def sample(self, batch_size, device):
        idx = np.random.randint(0, len(self), batch_size)
        t = lambda x: torch.as_tensor(x[idx], device=device)
        return t(self.obs), t(self.actions), t(self.rewards), t(self.next_obs), t(self.dones)


def epsilon_at(step, eps_start, eps_end, decay_steps):
    return max(eps_end, eps_start - (eps_start - eps_end) * step / decay_steps)


def train(level=1, total_steps=30_000, k=4, gamma=0.99, lr=5e-4, batch_size=64,
          buffer_size=50_000, learning_starts=1_000, train_freq=1, target_update=1_000,
          eps_start=1.0, eps_end=0.05, eps_fraction=0.4, seed=0, device=None, **env_kw):
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)

    env = make_env(level, k=k, **env_kw)
    obs_shape = env.observation_space.shape
    n_actions = env.action_space.n
    q = QNetwork(obs_shape[0], obs_shape[1], n_actions).to(device)
    q_target = QNetwork(obs_shape[0], obs_shape[1], n_actions).to(device)
    q_target.load_state_dict(q.state_dict())
    opt = torch.optim.Adam(q.parameters(), lr=lr)
    buffer = ReplayBuffer(buffer_size, obs_shape)

    obs, _ = env.reset(seed=seed)
    ep_return, ep_returns, ep_scores = 0.0, [], []
    t0 = time.time()
    for step in range(total_steps):
        # --- politique epsilon-greedy
        eps = epsilon_at(step, eps_start, eps_end, eps_fraction * total_steps)
        if random.random() < eps:
            action = env.action_space.sample()
        else:
            with torch.no_grad():
                action = q(torch.as_tensor(obs, device=device)[None]).argmax(1).item()

        next_obs, reward, term, trunc, info = env.step(action)
        # on ne coupe le bootstrap QUE sur une vraie fin (terminated), pas sur la troncature
        buffer.add(obs, action, reward, next_obs, float(term))
        obs = next_obs
        ep_return += reward
        if term or trunc:
            ep_returns.append(ep_return); ep_scores.append(info["score"])
            obs, _ = env.reset()
            ep_return = 0.0

        # --- mise a jour : cible de Bellman y = r + gamma * max_a' Q_target(s', a')
        if step >= learning_starts and step % train_freq == 0:
            o, a, r, o2, d = buffer.sample(batch_size, device)
            with torch.no_grad():
                y = r + gamma * (1 - d) * q_target(o2).max(1).values
            q_sa = q(o).gather(1, a[:, None]).squeeze(1)
            loss = F.smooth_l1_loss(q_sa, y)
            opt.zero_grad(); loss.backward()
            nn.utils.clip_grad_norm_(q.parameters(), 10)
            opt.step()

        if step % target_update == 0:
            q_target.load_state_dict(q.state_dict())

        if (step + 1) % 5_000 == 0 and ep_returns:
            print(f"step {step+1:7d} | eps {eps:.2f} | retour moyen (20 ep.) {np.mean(ep_returns[-20:]):6.2f}"
                  f" | nourriture {np.mean(ep_scores[-20:]):5.2f} | {time.time()-t0:5.0f}s")
    return q, ep_returns


def evaluate(q, level=1, k=4, episodes=20, gif=None, device=None):
    device = device or next(q.parameters()).device
    env = make_env(level, k=k)
    scores = []
    for ep in range(episodes):
        obs, _ = env.reset(seed=10_000 + ep)
        frames, done = [env.unwrapped.render()], False
        while not done:
            with torch.no_grad():
                a = q(torch.as_tensor(obs, device=device)[None]).argmax(1).item()
            obs, r, term, trunc, info = env.step(a)
            frames.append(env.unwrapped.render())
            done = term or trunc
        scores.append(info["score"])
        if gif and ep == 0:
            save_gif(frames, gif)
    return np.mean(scores)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--level", type=int, default=1)
    p.add_argument("--steps", type=int, default=30_000)
    p.add_argument("--device", default=None)
    args = p.parse_args()
    q, _ = train(level=args.level, total_steps=args.steps, device=args.device)
    print("score glouton moyen :", evaluate(q, level=args.level, gif=f"animations/dqn_niveau{args.level}.gif"))
    torch.save(q.state_dict(), f"animations/dqn_niveau{args.level}.pt")
