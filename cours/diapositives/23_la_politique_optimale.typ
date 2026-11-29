#import "../theme.typ": *

#slide[La politique optimale][
  But : trouver $pi^*$ qui maximise le retour espéré.
  - Observabilité totale : $pi^* (o) in arg max_a q_(pi^*) (s, a)$.
  - Observabilité partielle : on moyenne sur ce que l'état *pourrait* être, $b_pi (s | o)$ :
  $ pi^* (a | o) > 0 quad "seulement si" quad a in arg max_(a') sum_s b_(pi^*)(s | o) thin q_(pi^*)(s, a') $
  #v(0.2cm)
  *Programmation dynamique* : si $p$ est connue et petite, on peut résoudre les équations de Bellman exactement.
  #boxed(color: red)[En pratique, $p$ est *inconnue* et $cal(S)$ est *gigantesque* (AntGrid niveau 4 : positions × caps × points de vie × ... ≫ $10^(12)$). \ → on apprend *par interaction*, en améliorant progressivement la politique.]
]
