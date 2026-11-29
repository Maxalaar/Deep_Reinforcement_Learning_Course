"""AntGrid : un petit jeu de fourmis pour apprendre le Deep Q-Learning.

On controle la fourmi bleue. Elle doit ramasser de la nourriture (+1) en
evitant les fourmis rouges qui la poursuivent et la mordent (-1 PV par pas).
La fourmi bleue peut mordre (action BITE) pour etourdir les fourmis rouges
adjacentes pendant quelques pas.

Observation : tenseur (C, n, n) de canaux binaires
    0 murs | 1 nourriture | 2 fourmi bleue | 3 fourmis rouges actives
    4 fourmis rouges etourdies | 5 points de vie (plan constant = hp / hp_max)
Une seule image ne donne PAS la direction des fourmis rouges : l'observation
n'est pas markovienne -> on empile les k dernieres images (FrameStack).
"""

from collections import deque

import gymnasium as gym
import numpy as np
from gymnasium import spaces

UP, DOWN, LEFT, RIGHT, BITE = range(5)
ACTION_NAMES = ["haut", "bas", "gauche", "droite", "mordre"]
MOVES = {UP: (-1, 0), DOWN: (1, 0), LEFT: (0, -1), RIGHT: (0, 1)}

LEVELS = {
    1: dict(size=5, n_walls=0, n_food=1, n_enemies=0, max_steps=50),
    2: dict(size=7, n_walls=6, n_food=2, n_enemies=0, max_steps=100),
    3: dict(size=8, n_walls=6, n_food=2, n_enemies=1, max_steps=150),
    4: dict(size=10, n_walls=12, n_food=3, n_enemies=3, max_steps=200),
}

N_CHANNELS = 6


class AntGridEnv(gym.Env):
    metadata = {"render_modes": ["rgb_array"], "render_fps": 6}

    def __init__(self, level=1, render_mode=None, layout_seed=0, random_layout=False,
                 hp=10, detect_radius=4, enemy_speed=0.75, stun_steps=3,
                 food_reward=1.0, damage_penalty=0.2, death_penalty=1.0, **overrides):
        cfg = dict(LEVELS[level])
        cfg.update(overrides)
        self.size = cfg["size"]
        self.n_walls = cfg["n_walls"]
        self.n_food = cfg["n_food"]
        self.n_enemies = cfg["n_enemies"]
        self.max_steps = cfg["max_steps"]
        self.hp_max = hp
        self.detect_radius = detect_radius
        self.enemy_speed = enemy_speed
        self.stun_steps = stun_steps
        self.food_reward = food_reward
        self.damage_penalty = damage_penalty
        self.death_penalty = death_penalty
        self.random_layout = random_layout
        self.render_mode = render_mode

        self.action_space = spaces.Discrete(5)
        self.observation_space = spaces.Box(0.0, 1.0, (N_CHANNELS, self.size, self.size), np.float32)

        self.walls = self._make_walls(np.random.default_rng(layout_seed))

    # ------------------------------------------------------------------ layout
    def _make_walls(self, rng):
        """Murs aleatoires, en garantissant que toutes les cases libres communiquent."""
        n = self.size
        while True:
            walls = np.zeros((n, n), bool)
            cells = rng.choice(n * n, self.n_walls, replace=False)
            walls.flat[cells] = True
            if self._connected(walls):
                return walls

    @staticmethod
    def _connected(walls):
        free = list(zip(*np.nonzero(~walls)))
        if not free:
            return False
        seen, todo = {free[0]}, [free[0]]
        while todo:
            r, c = todo.pop()
            for dr, dc in MOVES.values():
                q = (r + dr, c + dc)
                if 0 <= q[0] < walls.shape[0] and 0 <= q[1] < walls.shape[1] and not walls[q] and q not in seen:
                    seen.add(q)
                    todo.append(q)
        return len(seen) == len(free)

    def _free(self, p):
        r, c = p
        return 0 <= r < self.size and 0 <= c < self.size and not self.walls[r, c]

    def _empty_cell(self):
        """Case libre : ni mur, ni fourmi, ni nourriture."""
        taken = {self.ant} | set(self.food) | {e["pos"] for e in self.enemies}
        free = [p for p in zip(*np.nonzero(~self.walls)) if p not in taken]
        return tuple(int(x) for x in free[self.np_random.integers(len(free))])

    # -------------------------------------------------------------- gym API
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        if self.random_layout:
            self.walls = self._make_walls(self.np_random)
        self.ant, self.food, self.enemies = (-1, -1), [], []
        self.ant = self._empty_cell()
        self.heading = DOWN
        for _ in range(self.n_food):
            self.food.append(self._empty_cell())
        for _ in range(self.n_enemies):
            pos = self._empty_cell()
            while abs(pos[0] - self.ant[0]) + abs(pos[1] - self.ant[1]) < 3 and self.size > 5:
                pos = self._empty_cell()
            self.enemies.append(dict(pos=pos, heading=int(self.np_random.integers(4)), stun=0))
        self.hp = self.hp_max
        self.t = 0
        self.score = 0
        self.last_bite = False
        return self._obs(), self._info()

    def step(self, action):
        action = int(action)
        reward = 0.0
        self.t += 1
        self.last_bite = action == BITE

        # 1. action de la fourmi bleue
        if action in MOVES:
            self.heading = action
            dr, dc = MOVES[action]
            nxt = (self.ant[0] + dr, self.ant[1] + dc)
            if self._free(nxt) and nxt not in {e["pos"] for e in self.enemies}:
                self.ant = nxt
        else:  # morsure : etourdit les fourmis rouges adjacentes
            for e in self.enemies:
                if self._dist(e["pos"], self.ant) == 1:
                    e["stun"] = self.stun_steps

        # 2. nourriture
        if self.ant in self.food:
            self.food.remove(self.ant)
            reward += self.food_reward
            self.score += 1
            self.food.append(self._empty_cell())

        # 3. fourmis rouges : deplacement puis morsures
        for e in self.enemies:
            if e["stun"] > 0:
                e["stun"] -= 1
            elif self.np_random.random() < self.enemy_speed:
                self._move_enemy(e)
        damage = sum(1 for e in self.enemies if e["stun"] == 0 and self._dist(e["pos"], self.ant) == 1)
        self.hp -= damage
        reward -= self.damage_penalty * damage

        terminated = self.hp <= 0
        if terminated:
            reward -= self.death_penalty
        truncated = self.t >= self.max_steps
        return self._obs(), reward, terminated, truncated, self._info()

    @staticmethod
    def _dist(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def _move_enemy(self, e):
        others = {o["pos"] for o in self.enemies if o is not e} | set(self.food)

        def ok(p):
            return self._free(p) and p not in others and p != self.ant

        d = self._dist(e["pos"], self.ant)
        if d <= self.detect_radius:  # poursuite : se rapprocher de la fourmi bleue
            cand = []
            for a, (dr, dc) in MOVES.items():
                p = (e["pos"][0] + dr, e["pos"][1] + dc)
                if ok(p) and self._dist(p, self.ant) < d:
                    cand.append((a, p))
            if cand:
                a, p = cand[self.np_random.integers(len(cand))]
                e["heading"], e["pos"] = a, p
                return
        # patrouille : garde son cap, tourne parfois ou si bloquee
        if self.np_random.random() < 0.15:
            e["heading"] = int(self.np_random.integers(4))
        for _ in range(8):
            dr, dc = MOVES[e["heading"]]
            p = (e["pos"][0] + dr, e["pos"][1] + dc)
            if ok(p):
                e["pos"] = p
                return
            e["heading"] = int(self.np_random.integers(4))

    def _obs(self):
        o = np.zeros((N_CHANNELS, self.size, self.size), np.float32)
        o[0] = self.walls
        for p in self.food:
            o[1][p] = 1
        o[2][self.ant] = 1
        for e in self.enemies:
            o[4 if e["stun"] > 0 else 3][e["pos"]] = 1
        o[5] = self.hp / self.hp_max
        return o

    def _info(self):
        return dict(score=self.score, hp=self.hp, t=self.t)

    # --------------------------------------------------------------- rendu
    def render(self, cell=48):
        return render_frame(self, cell)


# ====================================================================== rendu
SAND = np.array([238, 214, 170])
SAND2 = np.array([228, 200, 152])
WALL = np.array([110, 84, 62])
WALL2 = np.array([90, 66, 48])
FOOD = np.array([92, 170, 72])
BLUE = np.array([40, 90, 200])
RED = np.array([200, 50, 40])
STUN = np.array([215, 160, 150])


def _disk(img, cy, cx, r, color):
    h, w, _ = img.shape
    y, x = np.ogrid[:h, :w]
    img[(y - cy) ** 2 + (x - cx) ** 2 <= r * r] = color


def _ant(img, y0, x0, cell, heading, color):
    """Fourmi stylisee : abdomen, thorax, tete + pattes, orientee selon le cap."""
    dy, dx = MOVES.get(heading, (1, 0))
    cy, cx = y0 + cell / 2, x0 + cell / 2
    s = cell / 48
    leg = (color * 0.6).astype(int)
    py, px = -dx, dy  # vecteur perpendiculaire
    for k in (-1, 0, 1):  # pattes
        for side in (-1, 1):
            for t in np.linspace(0, 1, 8):
                ly = cy + k * 6 * s * dy + side * t * 14 * s * py + k * t * 3 * s * dy
                lx = cx + k * 6 * s * dx + side * t * 14 * s * px + k * t * 3 * s * dx
                _disk(img, ly, lx, 1.3 * s, leg)
    _disk(img, cy - 11 * s * dy, cx - 11 * s * dx, 8 * s, color)  # abdomen
    _disk(img, cy, cx, 5.5 * s, color)  # thorax
    _disk(img, cy + 10 * s * dy, cx + 10 * s * dx, 5 * s, color)  # tete
    for side in (-1, 1):  # antennes
        for t in np.linspace(0, 1, 6):
            _disk(img, cy + (14 + 6 * t) * s * dy + side * 5 * t * s * py,
                  cx + (14 + 6 * t) * s * dx + side * 5 * t * s * px, 1.1 * s, leg)


def render_frame(env, cell=48):
    n = env.size
    bar = cell // 3
    img = np.zeros((n * cell + bar, n * cell, 3), np.uint8)
    for r in range(n):
        for c in range(n):
            y0, x0 = bar + r * cell, c * cell
            tile = img[y0:y0 + cell, x0:x0 + cell]
            if env.walls[r, c]:
                tile[:] = WALL
                tile[cell // 2 - 2:cell // 2 + 2, :] = WALL2
                tile[:, cell // 2 - 2:cell // 2 + 2] = WALL2
            else:
                tile[:] = SAND if (r + c) % 2 == 0 else SAND2
    for (r, c) in env.food:
        y0, x0 = bar + r * cell, c * cell
        for oy, ox in [(-6, -5), (4, -7), (-3, 7), (7, 5)]:
            _disk(img, y0 + cell / 2 + oy * cell / 48, x0 + cell / 2 + ox * cell / 48, 5 * cell / 48, FOOD)
    for e in env.enemies:
        r, c = e["pos"]
        _ant(img, bar + r * cell, c * cell, cell, e["heading"], STUN if e["stun"] > 0 else RED)
    r, c = env.ant
    _ant(img, bar + r * cell, c * cell, cell, env.heading, BLUE)
    if env.last_bite:
        dy, dx = MOVES[env.heading]
        _disk(img, bar + r * cell + cell / 2 + 20 * dy * cell / 48, c * cell + cell / 2 + 20 * dx * cell / 48,
              4 * cell / 48, np.array([255, 230, 60]))
    # barre de vie
    img[:bar] = (40, 40, 40)
    w = int(n * cell * max(env.hp, 0) / env.hp_max)
    img[3:bar - 3, 3:max(w - 3, 3)] = (80, 200, 90)
    return img


# ================================================================ wrappers
class FrameStack(gym.Wrapper):
    """Empile les k dernieres observations le long des canaux : (k*C, n, n)."""

    def __init__(self, env, k=4):
        super().__init__(env)
        self.k = k
        self.frames = deque(maxlen=k)
        c, h, w = env.observation_space.shape
        self.observation_space = spaces.Box(0.0, 1.0, (k * c, h, w), np.float32)

    def reset(self, **kw):
        obs, info = self.env.reset(**kw)
        for _ in range(self.k):
            self.frames.append(obs)
        return np.concatenate(self.frames), info

    def step(self, action):
        obs, r, term, trunc, info = self.env.step(action)
        self.frames.append(obs)
        return np.concatenate(self.frames), r, term, trunc, info


def make_env(level=1, k=4, **kw):
    return FrameStack(AntGridEnv(level=level, **kw), k=k)


def save_gif(frames, path, fps=6):
    from PIL import Image
    imgs = [Image.fromarray(f) for f in frames]
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=int(1000 / fps), loop=0)


if __name__ == "__main__":
    env = AntGridEnv(level=4)
    obs, _ = env.reset(seed=0)
    frames, total, done = [env.render()], 0.0, False
    while not done:
        obs, r, term, trunc, info = env.step(env.action_space.sample())
        total += r
        frames.append(env.render())
        done = term or trunc
    print("agent aleatoire niveau 4 :", info, "retour", round(total, 2))
    save_gif(frames, "animations/aleatoire_niveau4.gif")
