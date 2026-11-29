#import "../theme.typ": *

#slide[L'algorithme DQN][
  #set text(size: 16.5pt)
  #block(fill: luma(245), inset: 14pt, radius: 6pt, width: 100%)[
    Initialiser $#q _phi$, $#q _(phi^-) <- #q _phi$, buffer $cal(D)$ vide \
    *pour* $t = 1, ..., N$ : \
    #h(1em) $epsilon <- $ décroissance linéaire de $1$ à $0.05$ \
    #h(1em) $a <- $ aléatoire avec proba $epsilon$, sinon $arg max_a #q _phi (o, a)$ \
    #h(1em) jouer $a$, observer $r, o'$, terminé $d$ ; ajouter $(o, a, r, o', d)$ à $cal(D)$ \
    #h(1em) *si* $|cal(D)| >$ seuil : \
    #h(2em) tirer un mini-batch, calculer $y = r + gamma (1 - d) max_(a') #q _(phi^-)(o', a')$ \
    #h(2em) un pas de gradient sur $ell(#q _phi (o, a) - y)$ \
    #h(1em) *tous les* $C$ *pas* : $phi^- <- phi$ \
    #h(1em) $o <- o'$ (ou reset si fin d'épisode)
  ]
  Hyperparamètres typiques : $gamma = 0.99$, taux d'apprentissage $= 5 dot 10^(-4)$, batch 64, buffer $5 dot 10^4$, $C = 1000$.
]
