# 0010. .docx y PDF como entradas principales; el .docx se lee y también se renderiza

- Estado: Aceptada
- Fecha: 2026-12-29

## Contexto
La hoja de ruta empezaba el autofix por Typst. Los informes con los que se prueba prolijito se
escriben en Word, LibreOffice o Google Docs, y todos exportan `.docx` y PDF.

Además, un PDF no guarda la estructura del documento: qué es un título, una tabla o un epígrafe se
deduce de la posición del texto. De ahí salieron casi todos los errores falsos corregidos después de
la 0.3.1. Un `.docx` sí la declara: estilos de título, tablas, campos de índice, alineación,
interlineado, tamaño y márgenes.

## Opciones
- **A — Solo PDF.** Sin cambios. La estructura se sigue deduciendo y no hay nada que corregir.
- **B — Convertir el .docx a PDF y medir solo el PDF.** Simple, pero descarta los datos exactos.
- **C — Leer solo el XML del .docx.** Exacto en lo declarado, pero no sabe en qué página cae cada
  cosa ni qué fuente se usó de verdad. Contradice el ADR 0002.
- **D — Las dos fuentes.** El XML dice **qué es** cada elemento; el PDF renderizado, **cómo quedó**.

## Decisión
Opción D, detrás del puerto `Measurer`: un medidor de `.docx` que devuelve las mismas `Measurements`.
Las reglas, los perfiles y los reportes no cambian.

| Medición | Fuente |
|---|---|
| Títulos, tablas, epígrafes, índices presentes | XML |
| Tamaño, alineación e interlineado declarados | XML, resolviendo la herencia de estilos |
| Página de cada título, fuente usada, interlineado resultante | PDF renderizado |

- Si las dos fuentes no coinciden, manda el PDF (ADR 0002) y el hallazgo sale como `revisar`.
- El `.docx` se lee con la biblioteca estándar (`zipfile` y `ElementTree`), con límite de tamaño y
  rechazo de DTD: es un archivo ajeno. Sin dependencias nuevas de Python.
- El render usa LibreOffice dentro de la imagen.
- Si la persona también entrega el PDF que exportó, se mide ese: es lo que va a ver quien corrige.
- El primer `fix` se hace sobre `.docx`. Typst queda para después.

## Consecuencias
- La imagen crece (hoy 283 MB). Hay que medir cuánto y decidir si se publica una variante aparte.
- LibreOffice no pagina igual que Word: los números de página de un `.docx` son aproximados. Las
  reglas que dependen de la página tienen que decirlo.
- En un PDF suelto la estructura se sigue deduciendo. Un PDF etiquetado también la declara, y podría
  aprovecharse más adelante.
