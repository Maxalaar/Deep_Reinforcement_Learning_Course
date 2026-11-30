#import "../theme.typ": *

#slide[Critic-only : la politique gloutonne][
  On apprend $#q (o, a)$, une estimation de $q_pi$, à partir des seules observations.
  $ pi(a | o) = cases(1 & "si" a = arg max_(a') #q (o, a'), 0 & "sinon") $
  #boxed[La politique n'est pas représentée à part : elle *découle* de $#q$, en choisissant l'action de plus grande valeur. D'où le nom _critic-only_ : il n'y a que le « critique », qui juge les actions.]
]
