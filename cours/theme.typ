// Thème commun à toutes les diapositives.
// Chaque diapositive fait : #import "../theme.typ": *
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge

#let blue = rgb("#2858c8")
#let red = rgb("#c83228")
#let green = rgb("#3f8f3a")
#let dark = rgb("#2b2b2b")

// Règles globales, appliquées dans cours.typ par `#show: theme`
#let theme(doc) = {
  set page(paper: "presentation-16-9", margin: (x: 1.6cm, top: 1.9cm, bottom: 1.1cm),
    footer: context {
      set text(size: 11pt, fill: gray)
      [Apprentissage par renforcement profond #h(1fr) #counter(page).display()]
    })
  set text(font: ("TeX Gyre Heros", "DejaVu Sans"), size: 18pt, lang: "fr", fill: dark)
  show math.equation: set text(font: "New Computer Modern Math")
  set list(marker: text(fill: blue)[▸])
  set enum(numbering: n => text(fill: blue, weight: "bold")[#n.])
  show strong: set text(fill: blue)
  doc
}

#let slide(title, body) = {
  pagebreak(weak: true)
  place(top + left, dy: -1.25cm, text(size: 26pt, weight: "bold", fill: blue, title))
  place(top + left, dy: -0.35cm, line(length: 100%, stroke: 1.5pt + blue.lighten(60%)))
  v(0.3cm)
  body
}

#let section(title, sub) = {
  pagebreak(weak: true)
  set page(fill: blue, footer: none)
  align(horizon + left, {
    text(size: 38pt, weight: "bold", fill: white, title)
    if sub != none { v(0.4cm); text(size: 20pt, fill: white.darken(10%), sub) }
  })
}

#let boxed(body, color: blue) = block(width: 100%, inset: 12pt, radius: 6pt,
  fill: color.lighten(88%), stroke: (left: 4pt + color), body)
#let ant = text(fill: blue, weight: "bold")[fourmi bleue]
#let fig(path, ..args) = image("figures/" + path, ..args)
#let q = $hat(q)$
