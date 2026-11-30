// Thème HTML des diapositives : chaque diapositive occupe tout l'écran, on passe de
// l'une à l'autre avec les flèches du clavier (ou la barre d'espace), « f » met en
// plein écran. Les GIF sont animés.
//
// Compiler : typst compile --features html --format html cours/cours.typ cours/cours.html
#import "@preview/fletcher:0.5.8" as fletcher: diagram, edge, node

#let blue = rgb("#2858c8")
#let red = rgb("#c83228")
#let green = rgb("#3f8f3a")

#let css = ```css
html { scroll-snap-type: y mandatory; }
body {
  margin: 0;
  background: #ffffff;
  color: #2b2b2b;
  font-family: "TeX Gyre Heros", "Helvetica Neue", Helvetica, Arial, sans-serif;
}
.slide {
  box-sizing: border-box;
  width: 100vw;
  height: 100vh;
  padding: 3.5vh 4vw 7vh;
  scroll-snap-align: start;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
  font-size: min(3.7vh, 2.05vw);
  line-height: 1.35;
}
.slide h2 {
  color: #2858c8;
  font-size: 1.55em;
  margin: 0 0 0.5em;
  padding-bottom: 0.2em;
  border-bottom: 0.08em solid #b7c8ee;
}
.footer {
  position: absolute;
  right: 4vw;
  bottom: 2.2vh;
  font-size: 0.6em;
  color: #8a8a8a;
  display: flex;
  gap: 0.8em;
  align-items: center;
}
.footer .part { color: #2858c8; font-weight: bold; }
.content {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 0.55em;
  min-height: 0;
}
.content p { margin: 0.2em 0; }
.content ul, .content ol { margin: 0.15em 0; padding-left: 1.2em; }
.content li { margin: 0.3em 0; }
strong { color: #2858c8; }
.title-slide .content { justify-content: center; }
.title-slide h1 { color: #2858c8; font-size: 2.6em; margin: 0 0 0.3em; }
.title-slide .subtitle { font-size: 1.25em; color: #555555; }
.columns { display: grid; gap: 1.6em; align-items: center; min-height: 0; }
.media { display: flex; flex-direction: column; align-items: center; gap: 0.35em; min-height: 0; }
.media img { max-width: 100%; object-fit: contain; border-radius: 0.4em; }
.media .caption { font-size: 0.75em; color: #555555; text-align: center; }
.box {
  border-left: 0.25em solid #2858c8;
  background: #eef2fb;
  padding: 0.5em 0.9em;
  border-radius: 0.4em;
}
.box.green { border-color: #3f8f3a; background: #eef6ed; }
.box.red { border-color: #c83228; background: #fbeeed; }
.equation { text-align: center; margin: 0.3em 0; }
svg.typst-frame { vertical-align: middle; }
.drawing { display: flex; justify-content: center; }
table {
  border-collapse: separate;
  border-spacing: 0;
  margin: 0.3em auto;
  border-radius: 0.5em;
  overflow: hidden;
  box-shadow: 0 0 0 1px #d6def3;
}
th, td { padding: 0.45em 0.9em; text-align: center; vertical-align: middle; }
th { background: #2858c8; color: #ffffff; font-weight: bold; }
th strong { color: #ffffff; }
td { border-top: 1px solid #e3e8f5; }
tr:nth-child(even) td { background: #f6f8fd; }
.algorithm { background: #f5f5f5; border-radius: 0.4em; padding: 0.6em 1em; }
.pill {
  display: inline-block;
  background: #2858c8;
  color: #ffffff;
  border-radius: 999px;
  padding: 0.12em 0.75em;
  font-weight: bold;
  white-space: nowrap;
}
.outline { display: grid; grid-template-columns: 1fr 1fr; gap: 0.7em 1.4em; }
.card {
  display: flex;
  align-items: center;
  gap: 0.7em;
  background: #eef2fb;
  border-radius: 0.6em;
  padding: 0.55em 0.9em;
  font-size: 1.1em;
}
.card .number {
  flex: none;
  width: 1.8em;
  height: 1.8em;
  border-radius: 50%;
  background: #2858c8;
  color: #ffffff;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
}
.eras { display: flex; flex-direction: column; gap: 0.45em; }
.era { display: grid; grid-template-columns: 6.5em 1fr; gap: 0.9em; align-items: center; }
.era .pill { text-align: center; }
.era .text {
  background: #f6f8fd;
  border-left: 0.2em solid #b7c8ee;
  border-radius: 0.4em;
  padding: 0.35em 0.8em;
}
```

#let javascript = ```js
const slides = Array.from(document.querySelectorAll(".slide"));
slides.forEach((slide, index) => {
  const number = slide.querySelector(".footer .number");
  if (number) { number.textContent = (index + 1) + " / " + slides.length; }
});
function currentSlide() {
  let best = 0, distance = Infinity;
  slides.forEach((slide, index) => {
    const top = Math.abs(slide.getBoundingClientRect().top);
    if (top < distance) { distance = top; best = index; }
  });
  return best;
}
document.addEventListener("keydown", (event) => {
  const next = ["ArrowRight", "ArrowDown", "PageDown", " "];
  const previous = ["ArrowLeft", "ArrowUp", "PageUp"];
  if (next.includes(event.key)) {
    event.preventDefault();
    slides[Math.min(currentSlide() + 1, slides.length - 1)].scrollIntoView();
  } else if (previous.includes(event.key)) {
    event.preventDefault();
    slides[Math.max(currentSlide() - 1, 0)].scrollIntoView();
  } else if (event.key === "f") {
    document.documentElement.requestFullscreen();
  }
});
```

// Règles globales, appliquées dans cours.typ par `#show: theme`
#let theme(doc) = {
  set text(font: ("TeX Gyre Heros", "DejaVu Sans"), size: 20pt, lang: "fr")
  show math.equation: set text(font: "New Computer Modern Math")
  // les formules sont dessinées en SVG (le HTML de Typst ne sait pas les écrire)
  show math.equation.where(block: false): it => box(html.frame(it))
  show math.equation.where(block: true): it => html.elem(
    "div",
    attrs: (class: "equation"),
    html.frame(it),
  )
  html.elem("style", css.text)
  doc
  html.elem("script", javascript.text)
}

// La partie en cours, affichée en bas de chaque diapositive : #part.update[...]
#let part = state("part", none)

#let footer = context {
  let current = part.get()
  html.elem("div", attrs: (class: "footer"))[
    #if current != none { html.elem("span", attrs: (class: "part"), current) }
    #html.elem("span", attrs: (class: "number"))
  ]
}

// Une diapositive : un titre et un contenu
#let slide(title, body) = html.elem("section", attrs: (class: "slide"))[
  #html.elem("h2", title)
  #html.elem("div", attrs: (class: "content"), body)
  #footer
]

// La diapositive de titre
#let title-slide(title, subtitle) = html.elem(
  "section",
  attrs: (class: "slide title-slide"),
)[
  #html.elem("div", attrs: (class: "content"))[
    #html.elem("h1", title)
    #html.elem("div", attrs: (class: "subtitle"), subtitle)
  ]
  #footer
]

// Plusieurs colonnes ; widths donne leurs largeurs relatives
#let columns(widths: none, ..items) = {
  let count = items.pos().len()
  let template = if widths == none { range(count).map(_ => "1fr").join(" ") } else {
    widths.map(w => str(w) + "fr").join(" ")
  }
  html.elem(
    "div",
    attrs: (class: "columns", style: "grid-template-columns: " + template + ";"),
    items.pos().map(item => html.elem("div", item)).join(),
  )
}

// Une image ou un GIF (animé) du dossier figures/, avec une légende facultative.
// size : côté d'une image carrée (tous les GIF sont carrés) ; height : hauteur seule.
#let media(path, caption: none, size: none, height: none) = {
  let style = if size != none { "width: " + size + "; height: " + size + ";" } else if (
    height != none
  ) { "height: " + height + ";" } else { "max-height: 52vh;" }
  html.elem("div", attrs: (class: "media"))[
    #html.elem("img", attrs: (src: "figures/" + path, style: style))
    #if caption != none { html.elem("div", attrs: (class: "caption"), caption) }
  ]
}

// Un encadré coloré : "blue", "green" ou "red"
#let boxed(body, color: "blue") = html.elem("div", attrs: (class: "box " + color), body)

// Un dessin Typst (diagramme...), rendu en SVG
#let drawing(body) = html.elem("div", attrs: (class: "drawing"), html.frame(body))

// Un bloc d'algorithme
#let algorithm(body) = html.elem("div", attrs: (class: "algorithm"), body)

// Une pastille colorée (dates...)
#let pill(body) = html.elem("span", attrs: (class: "pill"), body)

// Le programme : des cartes numérotées
#let outline(..items) = html.elem(
  "div",
  attrs: (class: "outline"),
  items
    .pos()
    .enumerate()
    .map(((index, item)) => html.elem("div", attrs: (class: "card"))[
      #html.elem("span", attrs: (class: "number"), str(index + 1))
      #html.elem("span", item)
    ])
    .join(),
)

// Une frise : des périodes avec une date en pastille
#let eras(..items) = html.elem(
  "div",
  attrs: (class: "eras"),
  items
    .pos()
    .map(((date, body)) => html.elem("div", attrs: (class: "era"))[
      #pill(date)
      #html.elem("div", attrs: (class: "text"), body)
    ])
    .join(),
)

#let q = $hat(q)$
