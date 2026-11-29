#import "../theme.typ": *

#slide[À retenir][
  1. L'apprentissage par renforcement apprend une *politique* par *interaction*, guidé seulement par une *récompense*.
  2. Le problème se formalise par un *processus de décision markovien* ; observabilité partielle → *empiler les images* ou mémoire.
  3. Le *retour* est récursif → *équations de Bellman* pour $v_pi$ et $q_pi$.
  4. *Critic-only* : apprendre $#q$, agir en $arg max$, explorer en $epsilon$-greedy.
  5. *DQN* = Q-learning + réseau + *replay buffer* + *réseau cible*.
  6. *Actor-critic* (PPO) : politique explicite + critique, gère les actions continues.
  #v(0.5cm)
  #boxed(color: green)[*En travaux dirigés* : vous codez un DQN avec PyTorch et vous apprenez à la #ant à survivre.]
]
