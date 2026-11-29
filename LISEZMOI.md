# Cours d'apprentissage par renforcement profond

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
- `cours/figures/` : images générées par `travaux_diriges/generer_figures.py`.

Compiler : `typst compile cours/cours.typ`

## Travaux dirigés (1 h 30)

- `travaux_diriges/ant_grid.py` : l'environnement AntGrid (source unique).
- `travaux_diriges/dqn_correction.py` : DQN corrigé en script (`python dqn_correction.py --level 1`).
- `travaux_diriges/a_distribuer/` : **à donner aux élèves** (notebook à trous + `ant_grid.py`).
- `travaux_diriges/correction/` : notebook corrigé + `ant_grid.py`.
- `travaux_diriges/animations/` : GIF (agent aléatoire par niveau, DQN entraîné).

Régénérer, depuis `travaux_diriges/`, avec l'environnement conda `Maxalaar_Reinforcement_Learning` :

- `python generer_notebooks.py` : les deux notebooks (et copie `ant_grid.py` dans les deux dossiers) ;
- `python generer_figures.py` : figures du cours et animations (entraîne un DQN, environ 1 à 2 min).

Après toute modification de `ant_grid.py`, relancer `generer_notebooks.py` pour mettre à jour les copies.
