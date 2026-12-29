# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/); versiones con
[SemVer](https://semver.org/lang/es/). Para la GitHub Action, usar el tag: `festradax07/prolijito@v0.3.1`.

## [Sin publicar]

### Agregado
- `EST-02`, `EST-03` y `EST-04` detectan un índice **vacío o sin actualizar** (está el título, pero
  ninguna entrada con número de página). Antes pasaba como presente.
- PDF de prueba `indice-largo.pdf`: índices y tablas de varias páginas, sin errores.

### Corregido
- Un índice que sigue en otra página se lee completo: sus entradas ya no se toman como epígrafes
  (daba `FIG-02`, `FIG-03`, `FIG-04` y `FIG-05` falsos).
- Las entradas de índice de dos o más renglones se leen como una sola (`TIT-01` y `FIG-05` falsos).
- Tablas con celdas largas, o partidas entre páginas a mitad de una celda: se reconocen como una sola
  (`FIG-03` y `FIG-07` falsos). Una lista con viñetas justificada ya no parece una tabla.
- Una mención que cae al principio del renglón («Tabla 5 y Figura 2)…») no es un epígrafe, y cuenta
  como referencia.
- `TIP-03`: los renglones cortos ya no hacen que una página mida interlineado doble.
- `TIT-03` no se repite por cada título cuando falta el índice o está vacío: lo informa `EST-02`.

## [0.3.1] — 2026-10-11

### Cambiado
- La GitHub Action usa la imagen publicada de su versión (`docker://ghcr.io/…:0.3.1`) en lugar de
  construirla en cada ejecución: arranca en segundos.

### Agregado
- `scripts/smoke-test.sh [imagen]`: 12 pruebas de una imagen (descarga, perfiles, plantilla, PDFs de
  prueba con su exit code, formatos de reporte, entrypoint de la Action). Lo usan la CI y la
  publicación, y sirve para probar una imagen a mano.
- La publicación verifica, ya con la imagen en GHCR, la imagen descargada y la Action tal como la
  usan otros repos.

## [0.3.0] — 2026-10-11

### Agregado
- Imagen publicada en GHCR: `ghcr.io/festradax07/prolijito` (amd64 y arm64), con las etiquetas
  `X.Y.Z`, `X.Y` y `latest`. La publica el workflow `release` al crear un tag de versión, después de
  verificar que el tag coincide con la versión del paquete y de probar la imagen con los PDFs de prueba.

### Cambiado
- `scripts/install.sh` descarga la imagen publicada de la misma versión que el repo clonado
  (antes había que usar `--build`). `--build` sigue disponible para construirla localmente.

## [0.2.0] — 2026-10-11

### Cambiado
- **Medidor de PDF propio**: el script de la cátedra de Taller de Proyecto II (UNLP) pasa a ser un
  fork dentro de `src/prolijito/adapters/pdf/`, con atribución en cada módulo y en `NOTICE.md`
  (ADR 0008). Se mide sin subproceso ni JSON intermedio; poppler sigue siendo la única dependencia.
- La rúbrica de TP2 se movió a `profiles/normas/unlp-tp2-rubrica.md`.
- `prolijito profiles --help` explica cómo crear un perfil propio con `--template`.

### Agregado
- Perfiles: `layout.epigrafes` por tipo (`{ figuras: debajo, tablas: arriba }`) y
  `estructura.caratula_pagina` (hasta qué página puede estar la carátula).
- Epígrafes con numeración de apéndice («Figura A1», «Tabla A1»).
- La carátula se busca antes del índice: una carta de presentación previa ya no la confunde, y esas
  páginas no se analizan como cuerpo.
- Interlineado medido por página y comparado contra la clase del perfil (antes, solo contra 1,5).
- README: guía para crear perfiles, con ejemplo y referencia de campos.

### Corregido
- Tablas: el texto justificado con huecos grandes ya no se toma como tabla; las celdas de varias
  líneas y las tablas que cruzan de página no generan «tabla sin epígrafe»; el epígrafe se asigna a
  la tabla más cercana (antes podía reportarse «arriba» un epígrafe que estaba debajo); un epígrafe
  justo arriba de la tabla cuenta (estilo APA).
- «No hay el índice de figuras» → «No hay índice de figuras (es opcional)».
- Espacios de más en los títulos leídos de un índice armado como tabla.
- Fragmentos de una misma línea en orden de izquierda a derecha.

## [0.1.0] — 2026-10-11

Primera versión (MVP).

- `prolijito check` sobre PDF con 22 reglas (`TIP`, `EST`, `TIT`, `FIG`, `LEN`) y exit codes.
- Reportes en Markdown, JSON y anotaciones de GitHub, con «cómo arreglar» en Docs, Word, LaTeX y Typst.
- Perfiles `informe-tecnico-es` y `unlp-tp2` con herencia (`extends`), esquema y plantilla.
- Imagen Docker, instalador (`prolijito` / `plj`) y GitHub Action (varios PDFs en `path`).
