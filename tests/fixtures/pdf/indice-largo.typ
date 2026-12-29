// Informe ficticio que cumple la norma, con lo que antes daba errores falsos: índice de tablas que
// sigue en otra página, entradas de dos renglones, tablas partidas entre páginas y celdas largas.
#set document(title: "Informe con índice largo")
#set page(paper: "a4", margin: 2.5cm, numbering: "1")
#set text(lang: "es", size: 12pt)
#set par(justify: true, leading: 0.95em, spacing: 1.55em)
#set heading(numbering: "1.")
#show figure: set block(breakable: true)

#align(center)[
  #v(4cm)
  #text(size: 20pt, weight: "bold")[Informe con índice largo]
  #v(3cm)
  Grupo de ejemplo
  #v(0.5cm)
  1 de enero de 2026
]
#pagebreak()

#outline(title: [Índice])
#outline(title: [Índice de tablas], target: figure.where(kind: table))
#pagebreak()

#let parrafo = [
  La estación mide temperatura, humedad y presión cada cinco minutos y publica las lecturas en
  un servidor central que las almacena como series de tiempo. El diseño prioriza el bajo costo
  y el consumo reducido, de modo que el equipo funcione con una batería pequeña y un panel solar
  durante varias semanas sin mantenimiento.
]
#let larga = [Lectura validada contra la estación de referencia del mismo predio, con las
  diferencias registradas para calibrar los sensores antes de cada campaña de medición.]

= Mediciones
#for n in range(1, 31) [
  #parrafo La Tabla #n resume las lecturas de esa semana.
  #figure(
    table(
      columns: (3cm, 3cm, 5cm),
      [Sensor], [Lecturas], [Observaciones],
      ..for i in range(4) { ([Sensor #(i + 1)], [#(n * 10 + i)], if i == 1 { larga } else { [Sin novedades] }) },
    ),
    caption: if calc.rem(n, 7) == 0 [Lecturas de la semana #n en la estación de referencia y en la estación de bajo costo] else [Lecturas de la semana #n],
  )
]

#heading(numbering: none)[Bibliografía]
Autor de ejemplo. Título de una obra ficticia. Editorial de prueba, 2025.
