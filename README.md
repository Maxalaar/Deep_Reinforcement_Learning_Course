# Cours d'apprentissage par renforcement profond

**Travaux dirigés : cliquer ici pour ouvrir le notebook dans Google Colab**

[![Ouvrir dans Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Maxalaar/Deep_Reinforcement_Learning_Course/blob/main/travaux_diriges/travaux_diriges.ipynb)

## Code (`code/`, en anglais)

- `ant_grid_environment/` : l'environnement (`environment.py`) et les générateurs de niveaux (`level_generators.py`).
  Règles : 8 actions (se déplacer en haut, bas, gauche, droite ; attaquer en haut, bas, gauche, droite). Attaquer tue la fourmi rouge de la case voisine. Manger une nourriture : +1. Les fourmis rouges se déplacent sans pouvoir attaquer : au hasard avec la probabilité `red_ant_randomness` (paramètre de niveau, 1 par défaut), sinon d'un pas sur le plus court chemin vers la fourmi bleue. Une fourmi rouge sur la case de la fourmi bleue : la bleue est attrapée, −1, fin de l'épisode. L'épisode finit aussi quand il n'y a plus de nourriture, ou après `max_steps` pas.
  Observation : les 3 dernières vues empilées, forme (3, 7, 7). Une vue est le carré 7 × 7 centré sur la fourmi bleue (codes : -1 hors grille, 0 vide, 1 nourriture, 2 mur, 3 fourmi rouge, 4 case vide déjà visitée par la fourmi bleue : sa trace de phéromone, désactivable avec `pheromone=False`). Elle ne dépend pas de la taille de la grille. Le champ de vision est dessiné en bleu sur le rendu.
  Un générateur hérite de `LevelGenerator` et produit une nouvelle grille à chaque épisode. Disponibles : `EmptyGenerator(size_x, size_y, number_of_food=1)`, une grille vide avec la fourmi bleue et la nourriture placées au hasard. `PillarsGenerator(size_x, size_y, number_of_pillars=4)` ajoute des poteaux (murs) au hasard, sans jamais couper la grille en deux. `ArenaGenerator(size_x, size_y, number_of_food, number_of_pillars, number_of_red_ants)` combine nourriture, poteaux et fourmis rouges.
- `policy/` : `AbstractPolicy` (`act(observation, deterministic=False) -> action`, `learn(observations, actions, returns)`, `save(path)`, `load(path)`), `RandomPolicy`, `QTabularPolicy`, `QDeepPolicy`.
- `utilities/` : `make_episode(environment, policy, seed=None, video_path=None)` joue un épisode, renvoie la trajectoire (`Episode`) et, si `video_path` est donné, enregistre une vidéo (.mp4 ou .gif).
- `play.py` : un épisode avec la politique aléatoire. `train.py` : apprentissage Monte-Carlo.

Commandes, depuis `code/`, avec l'environnement conda `Maxalaar_Reinforcement_Learning` (vidéos dans `code/videos/`) :

- `python play.py` (grille 5 × 5 ; options `--size_x`, `--size_y`, `--max_steps`, `--seed`, `--text`)
- `python train.py --policy q_tabular --episodes 8000`
- `python train.py --policy q_deep --episodes 2000`

## Cours (1 h 30)

- `cours/cours.typ` : fichier principal, inclut les diapositives dans l'ordre.
- `cours/theme.typ` : mise en page et fonctions communes (`slide`, `section`, `boxed`, `fig`).
- `cours/diapositives/` : une diapositive par fichier, numérotées.
- `cours/figures/` : images du cours (générées avec l'ancien environnement, à régénérer).

Compiler : `typst compile cours/cours.typ`

## Travaux dirigés

- `travaux_diriges/travaux_diriges.ipynb` : le notebook à donner aux élèves.
- `travaux_diriges_correction/travaux_diriges_correction.ipynb` : la correction.

La première cellule fonctionne en local (elle utilise `../code`) et sur Google Colab (elle clone le dépôt GitHub, dont l'adresse est dans `REPOSITORY_URL`).
Elle installe aussi, dans le Python qui exécute le notebook, les paquets listés dans `requirements.txt` (déjà présents : rien n'est retéléchargé).

Lancer en local : ouvrir le notebook dans PyCharm avec l'interpréteur conda `Maxalaar_Reinforcement_Learning` (le dossier de travail doit être celui du notebook, ce qui est le cas par défaut).

Lien Google Colab à donner aux élèves :
https://colab.research.google.com/github/Maxalaar/Deep_Reinforcement_Learning_Course/blob/main/travaux_diriges/travaux_diriges.ipynb
