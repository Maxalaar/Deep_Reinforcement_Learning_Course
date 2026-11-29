#import "../theme.typ": *

#slide[La politique][
  $ pi : cal(O) -> Delta(cal(A)) #h(2cm) a tilde pi(dot | o) $
  - $pi(a | o)$ : probabilité de choisir $a$ quand on observe $o$.
  - La politique n'estime *pas explicitement* l'état caché : elle apprend directement quelle action est bonne pour une observation donnée.
  - Ici, politique *sans mémoire* : elle ne dépend que de $o$ (d'où le frame stacking).
  #v(0.3cm)
  #boxed[*Exemples dans AntGrid* \
    Politique aléatoire : $pi(a | o) = 1 slash 5$ pour tout $a$. \
    Politique « gloutonne naïve » : aller vers la nourriture la plus proche, ignorer les rouges.]
]
