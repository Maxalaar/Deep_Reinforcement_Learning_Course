"""Génère les figures du cours (../cours/figures/) et les animations (animations/)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from PIL import Image

from ant_grid import AntGridEnv, MOVES, make_env, save_gif
from dqn_correction import evaluate, train

ICI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ICI, "..", "cours", "figures")
ANIM = os.path.join(ICI, "animations")
os.makedirs(OUT, exist_ok=True)
save = lambda img, name: Image.fromarray(img).save(os.path.join(OUT, name))

# 1. un apercu de chaque niveau
for lvl, seed in [(1, 1), (2, 2), (3, 3), (4, 3)]:
    e = AntGridEnv(level=lvl); e.reset(seed=seed)
    for a in [0, 3, 1]:
        e.step(a)
    save(e.render(), f"level{lvl}.png")

# 1 bis. une animation d'agent aleatoire par niveau
os.makedirs(ANIM, exist_ok=True)
for lvl in [1, 2, 3, 4]:
    e = AntGridEnv(level=lvl); e.reset(seed=0)
    frames, done = [e.render()], False
    while not done:
        _, _, term, trunc, _ = e.step(e.action_space.sample())
        frames.append(e.render()); done = term or trunc
    save_gif(frames, os.path.join(ANIM, f"aleatoire_niveau{lvl}.gif"))

# 2. quatre images successives (frame stacking)
e = AntGridEnv(level=3); e.reset(seed=5)
for i in range(4):
    e.step(1 if i % 2 else 2)
    save(e.render(cell=40), f"stack{i}.png")

# 3. entrainement niveau 1 : courbe + carte de valeur
q, returns = train(level=1, total_steps=20_000, device="cpu")
evaluate(q, level=1, gif=os.path.join(ANIM, "dqn_niveau1.gif"))

fig, ax = plt.subplots(figsize=(6, 3.2))
r = np.array(returns)
ax.plot(r, color="#9bb6e6", lw=0.8, label="retour par épisode")
w = 20
ax.plot(np.arange(w - 1, len(r)), np.convolve(r, np.ones(w) / w, "valid"), color="#2858c8", lw=2, label="moyenne glissante")
ax.set_xlabel("épisode"); ax.set_ylabel("retour (nourriture)")
ax.spines[["top", "right"]].set_visible(False); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "learning_curve.png"), dpi=200)

env = AntGridEnv(level=1); env.reset(seed=0)
env.food = [(0, 4)]
n = env.size
V = np.full((n, n), np.nan); A = np.zeros((n, n), int)
for r_ in range(n):
    for c in range(n):
        if (r_, c) == (0, 4):
            continue
        env.ant = (r_, c)
        o = np.concatenate([env._obs()] * 4)
        with torch.no_grad():
            qs = q(torch.as_tensor(o)[None])[0].numpy()
        V[r_, c], A[r_, c] = qs.max(), qs.argmax()
fig, ax = plt.subplots(figsize=(4.2, 4.2))
im = ax.imshow(V, cmap="YlGn")
for r_ in range(n):
    for c in range(n):
        if (r_, c) == (0, 4):
            ax.text(c, r_, "🍃" if False else "★", ha="center", va="center", fontsize=22, color="#2a7a2a")
            continue
        if A[r_, c] in MOVES:
            dr, dc = MOVES[A[r_, c]]
            ax.arrow(c - 0.2 * dc, r_ - 0.2 * dr, 0.3 * dc, 0.3 * dr, head_width=0.15, color="#2858c8")
        ax.text(c, r_ + 0.35, f"{V[r_, c]:.1f}", ha="center", va="center", fontsize=8)
ax.set_xticks([]); ax.set_yticks([])
fig.colorbar(im, fraction=0.046, label=r"$\max_a \hat q(o,a)$")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "value_map.png"), dpi=200)
print("figures OK")
