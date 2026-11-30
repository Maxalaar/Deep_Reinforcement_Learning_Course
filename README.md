# Cours d'apprentissage par renforcement profond

**Travaux dirigés : cliquer ici pour ouvrir le notebook dans Google Colab**

[![Ouvrir dans Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Maxalaar/Deep_Reinforcement_Learning_Course/blob/main/code/travaux_diriges/travaux_diriges_student.ipynb)

## Code (`code/`, en anglais)

- `ant_grid_environment/` : l'environnement (`environment.py`) et les générateurs de niveaux (`level_generators.py`).
  Règles : 8 actions (se déplacer en haut, bas, gauche, droite ; attaquer en haut, bas, gauche, droite). Attaquer tue la fourmi rouge de la case voisine. Manger une nourriture : +1. Les fourmis rouges se déplacent sans pouvoir attaquer : au hasard avec la probabilité `red_ant_randomness` (paramètre de niveau, 1 par défaut), sinon d'un pas sur le plus court chemin vers la fourmi bleue. Une fourmi rouge sur la case de la fourmi bleue : la bleue est attrapée, −1, fin de l'épisode. L'épisode finit aussi quand il n'y a plus de nourriture, ou après `max_steps` pas.
  Observation : les 3 dernières vues empilées, forme (3, 7, 7). Une vue est le carré 7 × 7 centré sur la fourmi bleue (codes : -1 hors grille, 0 vide, 1 nourriture, 2 mur, 3 fourmi rouge, 4 case vide déjà visitée par la fourmi bleue : sa trace de phéromone, désactivable avec `pheromone=False`). Elle ne dépend pas de la taille de la grille. Le champ de vision est dessiné en bleu sur le rendu.
  Un générateur hérite de `LevelGenerator` et produit une nouvelle grille à chaque épisode. Disponibles : `EmptyGenerator(size_x, size_y, number_of_food=1)`, une grille vide avec la fourmi bleue et la nourriture placées au hasard. `PillarsGenerator(size_x, size_y, number_of_pillars=4)` ajoute des poteaux (murs) au hasard, sans jamais couper la grille en deux. `ArenaGenerator(size_x, size_y, number_of_food, number_of_pillars, number_of_red_ants)` combine nourriture, poteaux et fourmis rouges.
- `policy/` : `AbstractPolicy` (`act(observation, explore=True) -> action`, `learn(observations, actions, returns)`, `save(path)`, `load(path)`), `RandomPolicy`, `QTabularPolicy`, `QDeepPolicy`.
- `utilities/` : `make_episode` et `make_episodes` jouent des épisodes et peuvent les enregistrer en vidéo (.mp4 ou .gif) ; `evaluate_policy` calcule les statistiques d'une politique ; `ResultsTable`, `show_levels`, `print_triplets`, `plot_history` servent à l'affichage dans les notebooks.
- `course.py` : tous les imports des notebooks (`from course import *`).
- `requirements.txt` : les paquets Python nécessaires.
- `travaux_diriges/` : les notebooks des travaux dirigés (voir plus bas).
- `play.py` : un épisode avec la politique aléatoire. `train.py` : apprentissage Monte-Carlo.

Commandes, depuis `code/`, avec l'environnement conda `Maxalaar_Reinforcement_Learning` (les vidéos sont écrites dans `code/videos/`, ignoré par Git) :

- `python play.py` (grille 5 × 5 ; options `--size_x`, `--size_y`, `--max_steps`, `--seed`, `--text`)
- `python train.py --policy q_tabular --episodes 8000`
- `python train.py --policy q_deep --episodes 2000`

## Cours (1 h 30)

- `cours/cours.typ` : fichier principal, inclut les diapositives dans l'ordre.
- `cours/theme.typ` : mise en page et fonctions communes (`slide`, `section`, `boxed`, `fig`).
- `cours/diapositives/` : une diapositive par fichier, numérotées.
- `cours/figures/` : images du cours (générées avec l'ancien environnement, à régénérer).

Compiler : `typst compile cours/cours.typ`

## Travaux dirigés (`code/travaux_diriges/`)

- `travaux_diriges_correction.ipynb` : la correction. **C'est le seul notebook que l'on modifie.**
- `travaux_diriges_student.ipynb` : le notebook des étudiants, **généré** à partir de la correction (ne pas le modifier à la main).
- `make_student_notebook.py` : génère le notebook des étudiants. Dans la correction, chaque partie à faire écrire est encadrée par deux lignes `# >>> solution` et `# <<< solution` ; le script la remplace par `# TODO` et `raise NotImplementedError`. Les cellules marquées du tag `correction` sont retirées, et les sorties effacées.

Après chaque modification de la correction :

```
python code/travaux_diriges/make_student_notebook.py
```

La première cellule des notebooks fonctionne en local (le code est dans le dossier parent) et sur Google Colab (elle clone le dépôt GitHub, dont l'adresse est dans `REPOSITORY_URL`). Elle installe aussi les paquets de `code/requirements.txt` dans le Python qui exécute le notebook.

Lancer en local : ouvrir le notebook dans VSCodium avec le noyau de l'environnement conda (le dossier de travail doit être celui du notebook, ce qui est le cas par défaut).

Lien Google Colab à donner aux étudiants :
https://colab.research.google.com/github/Maxalaar/Deep_Reinforcement_Learning_Course/blob/main/code/travaux_diriges/travaux_diriges_student.ipynb
