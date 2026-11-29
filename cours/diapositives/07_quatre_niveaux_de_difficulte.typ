#import "../theme.typ": *

#slide[Quatre niveaux de difficulté][
  #grid(columns: 4, gutter: 0.5cm, align: center + bottom,
    fig("level1.png", height: 6.5cm), fig("level2.png", height: 6.5cm),
    fig("level3.png", height: 6.5cm), fig("level4.png", height: 6.5cm),
    [*1.* $5 times 5$ \ nourriture seule], [*2.* $7 times 7$ \ + murs],
    [*3.* $8 times 8$ \ + 1 ennemie], [*4.* $10 times 10$ \ + 3 ennemies],
  )
  #v(0.3cm)
  #align(center)[Question à garder en tête : *quelle stratégie* voudrait-on que la fourmi découvre seule ?]
]
