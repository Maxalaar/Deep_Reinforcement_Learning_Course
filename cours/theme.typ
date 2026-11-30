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
  counter-reset: slide;
}
.slide {
  box-sizing: border-box;
  width: 100vw;
  height: 100vh;
  padding: 4vh 5vw 5vh;
  scroll-snap-align: start;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
  font-size: min(3.3vh, 1.85vw);
  line-height: 1.35;
  counter-increment: slide;
}
.slide::after {
  content: counter(slide);
  position: absolute;
  right: 3vw;
  bottom: 2vh;
  font-size: 0.65em;
  color: #999999;
}
.slide h2 {
  color: #2858c8;
  font-size: 1.7em;
  margin: 0 0 0.6em;
  padding-bottom: 0.25em;
  border-bottom: 0.08em solid #b7c8ee;
}
.content {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 0.5em;
  min-height: 0;
}
.content p { margin: 0.25em 0; }
.content ul, .content ol { margin: 0.2em 0; padding-left: 1.3em; }
.content li { margin: 0.25em 0; }
strong { color: #2858c8; }
.title-slide .content { justify-content: center; }
.title-slide h1 { color: #2858c8; font-size: 2.6em; margin: 0 0 0.3em; }
.title-slide .subtitle { font-size: 1.3em; color: #555555; }
.columns { display: grid; gap: 1.5em; align-items: center; min-height: 0; }
.media { display: flex; flex-direction: column; align-items: center; gap: 0.3em; min-height: 0; }
.media img { max-width: 100%; max-height: 55vh; object-fit: contain; border-radius: 0.3em; }
.media .caption { font-size: 0.8em; color: #555555; text-align: center; }
.box {
  border-left: 0.25em solid #2858c8;
  background: #eef2fb;
  padding: 0.5em 0.9em;
  border-radius: 0.3em;
}
.box.green { border-color: #3f8f3a; background: #eef6ed; }
.box.red { border-color: #c83228; background: #fbeeed; }
.equation { text-align: center; margin: 0.3em 0; }
svg.typst-frame { vertical-align: middle; }
.drawing { display: flex; justify-content: center; }
table { border-collapse: collapse; margin: 0.3em auto; }
th, td { border: 1px solid #cccccc; padding: 0.4em 0.8em; text-align: center; vertical-align: middle; }
th { background: #eef2fb; color: #2858c8; }
.algorithm { background: #f5f5f5; border-radius: 0.3em; padding: 0.6em 1em; }
.small { font-size: 0.85em; }
.timeline td:last-child { text-align: left; }
```

#let javascript = ```js
const slides = Array.from(document.querySelectorAll(".slide"));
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

// Une diapositive : un titre et un contenu
#let slide(title, body) = html.elem("section", attrs: (class: "slide"))[
  #html.elem("h2", title)
  #html.elem("div", attrs: (class: "content"), body)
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

// Une image ou un GIF (animé) du dossier figures/, avec une légende facultative
#let media(path, caption: none, height: none) = {
  let style = if height == none { "" } else { "max-height: " + height + ";" }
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

// Un tableau dont la dernière colonne est alignée à gauche (textes longs)
#let timeline(body) = html.elem("div", attrs: (class: "timeline"), body)

#let small(body) = html.elem("div", attrs: (class: "small"), body)

#let ant = text(fill: blue, weight: "bold")[fourmi bleue]
#let q = $hat(q)$
