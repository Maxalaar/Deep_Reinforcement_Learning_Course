# Cours d'apprentissage par renforcement profond

**Travaux dirigés : cliquer ici pour ouvrir le notebook dans Google Colab**

[![Ouvrir dans Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Maxalaar/Deep_Reinforcement_Learning_Course/blob/main/travaux_diriges/travaux_diriges.ipynb)

## Code (`code/`, en anglais)

- `ant_grid_environment/` : l'environnement (`environment.py`), les générateurs de niveaux (`level_generators.py`) et les niveaux (`levels/*.txt`).
  Format d'un niveau : paramètres `key = value`, puis la grille : `#` mur, `.` vide, `B` fourmi bleue (obligatoire, une seule), `F` nourriture, `R` fourmi rouge.
- `policy/` : `AbstractPolicy` (`act(observation) -> action`, `learn(observations, actions, returns)`), `RandomPolicy`, `QTabularPolicy`, `QDeepPolicy`.
- `utilities/` : `make_episode(environment, policy, seed=None, video_path=None)` joue un épisode, renvoie la trajectoire (`Episode`) et, si `video_path` est donné, enregistre une vidéo (.mp4 ou .gif).
- `play.py` : un épisode avec la politique aléatoire. `train.py` : apprentissage Monte-Carlo.

Commandes, depuis `code/`, avec l'environnement conda `Maxalaar_Reinforcement_Learning` (vidéos dans `code/videos/`) :

- `python play.py ant_grid_environment/levels/level_3_one_red_ant.txt`
- `python play.py ant_grid_environment/levels/level_5_corridor.txt --text --seed 4`
- `python play.py ant_grid_environment/levels/level_2_walls.txt --generator random_start`
- `python train.py ant_grid_environment/levels/level_1_first_food.txt --policy q_tabular`
- `python train.py ant_grid_environment/levels/level_1_first_food.txt --policy q_deep --episodes 600`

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

Lancer en local : ouvrir le notebook dans PyCharm avec l'interpréteur conda `Maxalaar_Reinforcement_Learning` (le dossier de travail doit être celui du notebook, ce qui est le cas par défaut).

Lien Google Colab à donner aux élèves :
https://colab.research.google.com/github/Maxalaar/Deep_Reinforcement_Learning_Course/blob/main/travaux_diriges/travaux_diriges.ipynb
