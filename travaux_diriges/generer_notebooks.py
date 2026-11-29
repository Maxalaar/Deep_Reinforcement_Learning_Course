"""Construit les deux notebooks des travaux dirigés à partir d'une seule source :

Dans les cellules de code, les blocs
    # >>>
    ...solution...
    # <<<
sont remplaces par `raise NotImplementedError  # TODO` dans la version etudiant.
"""
import json
import re

CELLS = []
md = lambda s: CELLS.append(("markdown", s.strip("\n")))
code = lambda s: CELLS.append(("code", s.strip("\n")))

md(r"""
# Travaux dirigés : Deep Q-Network sur AntGrid

Objectif : apprendre à la **fourmi bleue** à ramasser de la nourriture, puis à survivre aux fourmis rouges, avec un **DQN** codé en PyTorch.

Fichier fourni : `ant_grid.py` (l'environnement), à placer à côté de ce notebook. Les cellules marquées `TODO` sont à compléter.

| Partie | Contenu | Durée indicative |
|---|---|---|
| 0 | Découvrir l'environnement | 10 min |
| 1 | Réseau Q | 10 min |
| 2 | Replay buffer | 10 min |
| 3 | Politique ε-greedy | 5 min |
| 4 | Perte du DQN | 15 min |
| 5 | Boucle d'entraînement | 20 min |
| 6 | Analyse : carte de valeur | 10 min |
| 7 | Fourmis rouges et frame stacking | reste |
""")

code(r"""
import random, time
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib.pyplot as plt
from ant_grid import AntGridEnv, make_env, ACTION_NAMES, MOVES, save_gif

device = "cuda" if torch.cuda.is_available() else "cpu"
print(device)
""")

md(r"""
## 0. Découvrir l'environnement

AntGrid suit l'API **Gymnasium** : `obs, info = env.reset()` puis `obs, reward, terminated, truncated, info = env.step(action)`.

- Actions : `0 haut, 1 bas, 2 gauche, 3 droite, 4 mordre`.
- Observation : tenseur `(6, n, n)` : murs, nourriture, fourmi bleue, rouges actives, rouges étourdies, PV.
- `terminated` : la fourmi est morte. `truncated` : limite de temps atteinte.

**Q0.** Faites jouer un agent aléatoire sur le niveau 1 et le niveau 4. Quel score moyen (nourriture ramassée) obtient-il ? Affichez une image avec `plt.imshow(env.render())`.
""")

code(r"""
def random_score(level, episodes=20):
    env = AntGridEnv(level=level)
    scores = []
    for ep in range(episodes):
        obs, info = env.reset(seed=ep)
        done = False
        while not done:
            obs, r, term, trunc, info = env.step(env.action_space.sample())
            done = term or trunc
        scores.append(info["score"])
    return np.mean(scores)

for lvl in [1, 2, 3, 4]:
    print("niveau", lvl, "score aléatoire :", random_score(lvl))

env = AntGridEnv(level=4); env.reset(seed=0)
plt.imshow(env.render()); plt.axis("off");
""")

md(r"""
Avec le frame stacking, `make_env(level, k)` renvoie des observations de forme `(k*6, n, n)` : les $k$ dernières images empilées.
""")
code(r"""
env = make_env(level=1, k=4)
obs, _ = env.reset(seed=0)
print(obs.shape, env.action_space.n)
""")

md(r"""
## 1. Le réseau Q

Le réseau prend une observation `(C, n, n)` et renvoie **un vecteur de $|\mathcal{A}|$ valeurs** $\hat q(o, \cdot)$.

**Q1.** Complétez `QNetwork` : Conv 3×3 (32 canaux, `padding=1`), ReLU, Conv 3×3 (64), ReLU, Flatten, Linear 256, ReLU, Linear `n_actions`.
""")
code(r"""
class QNetwork(nn.Module):
    def __init__(self, in_channels, size, n_actions):
        super().__init__()
        # >>>
        self.net = nn.Sequential(
            nn.Conv2d(in_channels, 32, 3, padding=1), nn.ReLU(),
            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(),
            nn.Flatten(), nn.Linear(64 * size * size, 256), nn.ReLU(),
            nn.Linear(256, n_actions),
        )
        # <<<

    def forward(self, x):
        return self.net(x)

q_test = QNetwork(24, 5, 5)
print(q_test(torch.zeros(8, 24, 5, 5)).shape)  # attendu : torch.Size([8, 5])
""")

md(r"""
## 2. Le replay buffer

On stocke les transitions $(o, a, r, o', d)$ dans des tableaux de taille fixe (buffer **circulaire**) et on tire des mini-batchs **uniformément au hasard**.

**Q2.** Complétez `add` (écrire à l'indice `self.i` puis avancer circulairement) et `sample`.

*Pourquoi tirer au hasard plutôt que prendre les dernières transitions ?*
""")
code(r"""
class ReplayBuffer:
    def __init__(self, capacity, obs_shape):
        self.obs = np.zeros((capacity, *obs_shape), np.float32)
        self.next_obs = np.zeros((capacity, *obs_shape), np.float32)
        self.actions = np.zeros(capacity, np.int64)
        self.rewards = np.zeros(capacity, np.float32)
        self.dones = np.zeros(capacity, np.float32)
        self.capacity, self.i, self.full = capacity, 0, False

    def add(self, o, a, r, o2, d):
        # >>>
        self.obs[self.i], self.actions[self.i], self.rewards[self.i] = o, a, r
        self.next_obs[self.i], self.dones[self.i] = o2, d
        self.i = (self.i + 1) % self.capacity
        self.full = self.full or self.i == 0
        # <<<

    def __len__(self):
        return self.capacity if self.full else self.i

    def sample(self, batch_size):
        # renvoie 5 tenseurs sur `device` : obs, actions, rewards, next_obs, dones
        # >>>
        idx = np.random.randint(0, len(self), batch_size)
        t = lambda x: torch.as_tensor(x[idx], device=device)
        return t(self.obs), t(self.actions), t(self.rewards), t(self.next_obs), t(self.dones)
        # <<<
""")

md(r"""
## 3. Politique ε-greedy

$$\pi(a \mid o) = \begin{cases} 1 - \varepsilon + \frac{\varepsilon}{|\mathcal A|} & a = \arg\max_{a'} \hat q(o, a') \\ \frac{\varepsilon}{|\mathcal A|} & \text{sinon}\end{cases}$$

**Q3.** Complétez `epsilon_at` (décroissance linéaire de `eps_start` à `eps_end` en `decay_steps` pas, puis constant) et `select_action`.
""")
code(r"""
def epsilon_at(step, eps_start=1.0, eps_end=0.05, decay_steps=10_000):
    # >>>
    return max(eps_end, eps_start - (eps_start - eps_end) * step / decay_steps)
    # <<<

def select_action(q, obs, eps, n_actions):
    # >>>
    if random.random() < eps:
        return random.randrange(n_actions)
    with torch.no_grad():
        return q(torch.as_tensor(obs, device=device)[None]).argmax(1).item()
    # <<<

plt.plot([epsilon_at(s) for s in range(20_000)]); plt.xlabel("pas"); plt.ylabel("ε");
""")

md(r"""
## 4. La perte du DQN

Pour un mini-batch :
$$y = r + \gamma\,(1 - d)\,\max_{a'} \hat q_{\phi^-}(o', a') \qquad \mathcal L(\phi) = \text{Huber}\big(\hat q_\phi(o, a) - y\big)$$

**Q4.** Complétez `dqn_loss`.
- Aucune gradient ne doit traverser la cible $y$ (`torch.no_grad()`).
- Pour extraire $\hat q_\phi(o, a)$ de la sortie `(B, |A|)`, utilisez `.gather(1, a[:, None]).squeeze(1)`.
- Huber : `F.smooth_l1_loss`.

*Question : pourquoi $d$ doit-il valoir `terminated` et **pas** `terminated or truncated` ?*
""")
code(r"""
def dqn_loss(q, q_target, batch, gamma):
    o, a, r, o2, d = batch
    # >>>
    with torch.no_grad():
        y = r + gamma * (1 - d) * q_target(o2).max(1).values
    q_sa = q(o).gather(1, a[:, None]).squeeze(1)
    return F.smooth_l1_loss(q_sa, y)
    # <<<
""")

md(r"""
## 5. La boucle d'entraînement

**Q5.** Complétez la boucle. À chaque pas :
1. choisir une action ε-greedy, la jouer, stocker la transition (avec `d = terminated`) ;
2. si l'épisode est fini, `reset` et enregistrer le score ;
3. si `step >= learning_starts` : tirer un batch, calculer la perte, faire un pas d'optimisation (`zero_grad`, `backward`, `clip_grad_norm_(…, 10)`, `step`) ;
4. tous les `target_update` pas : copier les poids, `q_target.load_state_dict(q.state_dict())`.

Entraînez sur le **niveau 1** pendant 20 000 pas (≈ 1–2 min sur CPU). Score attendu : > 10.
""")
code(r"""
def train(level=1, k=4, total_steps=20_000, gamma=0.99, lr=5e-4, batch_size=64,
          buffer_size=50_000, learning_starts=1_000, target_update=1_000,
          eps_fraction=0.4, seed=0, log_every=5_000):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    env = make_env(level, k=k)
    obs_shape, n_actions = env.observation_space.shape, env.action_space.n
    q = QNetwork(obs_shape[0], obs_shape[1], n_actions).to(device)
    q_target = QNetwork(obs_shape[0], obs_shape[1], n_actions).to(device)
    q_target.load_state_dict(q.state_dict())
    opt = torch.optim.Adam(q.parameters(), lr=lr)
    buffer = ReplayBuffer(buffer_size, obs_shape)

    obs, _ = env.reset(seed=seed)
    scores, t0 = [], time.time()
    for step in range(total_steps):
        eps = epsilon_at(step, decay_steps=eps_fraction * total_steps)
        # >>>
        action = select_action(q, obs, eps, n_actions)
        next_obs, reward, term, trunc, info = env.step(action)
        buffer.add(obs, action, reward, next_obs, float(term))
        obs = next_obs
        if term or trunc:
            scores.append(info["score"])
            obs, _ = env.reset()

        if step >= learning_starts:
            loss = dqn_loss(q, q_target, buffer.sample(batch_size), gamma)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(q.parameters(), 10)
            opt.step()

        if step % target_update == 0:
            q_target.load_state_dict(q.state_dict())
        # <<<
        if (step + 1) % log_every == 0 and scores:
            print(f"pas {step+1:6d} | ε {eps:.2f} | score moyen (20 ép.) {np.mean(scores[-20:]):5.2f} | {time.time()-t0:4.0f}s")
    return q, scores

q1, scores1 = train(level=1)
plt.plot(scores1); plt.xlabel("épisode"); plt.ylabel("nourriture");
""")

md(r"""
**Évaluation.** On retire l'exploration (ε = 0) et on enregistre un GIF.
""")
code(r"""
def evaluate(q, level, k=4, episodes=20, gif=None):
    env = make_env(level, k=k)
    scores = []
    for ep in range(episodes):
        obs, _ = env.reset(seed=10_000 + ep)
        frames, done = [env.unwrapped.render()], False
        while not done:
            obs, r, term, trunc, info = env.step(select_action(q, obs, 0.0, 5))
            frames.append(env.unwrapped.render())
            done = term or trunc
        scores.append(info["score"])
        if gif and ep == 0:
            save_gif(frames, gif)
    return np.mean(scores)

print("score glouton :", evaluate(q1, level=1, gif="dqn_niveau1.gif"))
""")

md(r"""
## 6. Analyse : la carte de valeur

**Q6.** Fixez la nourriture dans un coin et, pour chaque case de la fourmi, calculez $\max_a \hat q(o, a)$ et l'action gloutonne. Affichez la carte (`plt.imshow`) avec des flèches.

- Comment la valeur évolue-t-elle avec la distance à la nourriture ? Comparez avec $\gamma^{\text{distance}}$.
- Les flèches forment-elles un plus court chemin ?
""")
code(r"""
env = AntGridEnv(level=1); env.reset(seed=0)
food = (0, 4); env.food = [food]
n = env.size
V = np.full((n, n), np.nan); A = np.zeros((n, n), int)
# >>>
for r in range(n):
    for c in range(n):
        if (r, c) == food:
            continue
        env.ant = (r, c)
        o = np.concatenate([env._obs()] * 4)
        with torch.no_grad():
            qs = q1(torch.as_tensor(o, device=device)[None])[0].cpu().numpy()
        V[r, c], A[r, c] = qs.max(), qs.argmax()
# <<<
plt.imshow(V, cmap="YlGn"); plt.colorbar()
for r in range(n):
    for c in range(n):
        if A[r, c] in MOVES and (r, c) != food:
            dr, dc = MOVES[A[r, c]]
            plt.arrow(c - 0.2 * dc, r - 0.2 * dr, 0.3 * dc, 0.3 * dr, head_width=0.15)
plt.title("max_a q(o, a) et action gloutonne");
""")

md(r"""
## 7. Fourmis rouges et frame stacking

**Q7.** Entraînez sur le **niveau 3** (une fourmi rouge) avec `k=4` puis `k=1`, 100 000 pas chacun (sur GPU si possible ; sinon réduisez à 50 000).

- Lequel marche le mieux ? Pourquoi une seule image ne suffit-elle pas (pensez au cap de la fourmi rouge) ?
- Regardez le GIF : la fourmi utilise-t-elle l'action *mordre* ? Fuit-elle ?
- Essayez ensuite le niveau 4.
""")
code(r"""
q3, s3 = train(level=3, k=4, total_steps=100_000, log_every=10_000)
print("k=4 :", evaluate(q3, level=3, k=4, gif="dqn_niveau3.gif"))
""")
code(r"""
q3b, s3b = train(level=3, k=1, total_steps=100_000, log_every=10_000)
print("k=1 :", evaluate(q3b, level=3, k=1))
""")

md(r"""
## Bonus

1. **Double DQN** : remplacez la cible par $y = r + \gamma (1-d)\, \hat q_{\phi^-}\big(o', \arg\max_{a'} \hat q_\phi(o', a')\big)$. Différence ?
2. **Sans réseau cible** (`target_update=1`) ou **sans replay** (`batch_size=1`, `buffer_size=1`) : que se passe-t-il ?
3. **γ** : comparez $\gamma = 0.5$ et $\gamma = 0.99$ au niveau 3. Quelle fourmi est la plus « prudente » ?
4. **Récompenses** : changez `damage_penalty` dans `AntGridEnv(..., damage_penalty=...)`. Le comportement change-t-il ?
""")


def to_nb(solution):
    cells = []
    for kind, src in CELLS:
        if kind == "code" and not solution:
            src = re.sub(r"( *)# >>>\n.*?# <<<", lambda m: f"{m.group(1)}# TODO\n{m.group(1)}raise NotImplementedError",
                         src, flags=re.S)
        elif kind == "code":
            src = re.sub(r" *# (>>>|<<<)\n?", "", src)
        cell = {"cell_type": kind, "metadata": {}, "source": src.splitlines(keepends=True)}
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        cells.append(cell)
    return {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
            "nbformat": 4, "nbformat_minor": 5}


import os
import shutil

ICI = os.path.dirname(os.path.abspath(__file__))
for dossier, name, sol in [("a_distribuer", "travaux_diriges_dqn.ipynb", False),
                           ("correction", "travaux_diriges_dqn_correction.ipynb", True)]:
    os.makedirs(os.path.join(ICI, dossier), exist_ok=True)
    shutil.copy(os.path.join(ICI, "ant_grid.py"), os.path.join(ICI, dossier, "ant_grid.py"))
    with open(os.path.join(ICI, dossier, name), "w") as f:
        json.dump(to_nb(sol), f, indent=1, ensure_ascii=False)
print("ok")
