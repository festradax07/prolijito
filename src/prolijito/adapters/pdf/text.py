"""Normalización de texto y patrones compartidos por el medidor.

Basado en `analizar_pdf.py` de la cátedra Taller de Proyecto II (UNLP),
https://github.com/tpII/ia-guidelines-taller (commit 65d2258). MIT, ver NOTICE.md.
"""

from __future__ import annotations

import re
import unicodedata

from prolijito.domain import CaptionKind

# Grupos: 1 tipo, 2 letra de apéndice opcional («A» en «Figura A1»), 3 número.
CAPTION = re.compile(
    r"^(Figura|Fig\.|Tabla|Imagen|Gr[aá]fico|Cuadro|Ilustraci[oó]n)\s*([A-Z]?)(\d+)\b",
    re.IGNORECASE,
)
TOC_LINE = re.compile(r"^(?P<t>.+?)\s*(?:(?:\s*[.\u2026]){2,}|\s{2,})\s*(?P<p>\d{1,3})\s*$")
# Puntos de relleno hasta el número de página: solo aparecen en un índice. Más estricto que
# TOC_LINE, que también acepta huecos y coincide con filas de tablas terminadas en un número.
LEADERS = re.compile(r"(?:\s*[.\u2026]){3,}\s*\d{1,3}\s*$")
INVISIBLE = re.compile("[\u2060\u200b\ufeff\u00a0]")  # espacios invisibles o no separables
NUMBERED = re.compile(r"^(\d+(\.\d+)*\.?|[a-z]\)|[IVX]+\.)\s+")
BULLET = re.compile(  # \uf0b7: viñeta de la fuente Symbol (Word, LibreOffice)
    r"^\s*([\uf0b7\u2022\u25cf\u25aa\u25e6\u2023\-\u2013*]|\d{1,2}[.)]|[a-z][.)])\s"
)


_TABLE_WORDS = ("tabla", "cuadro")


def caption_kind(text: str) -> CaptionKind | None:
    """Tipo de un epígrafe («Tabla 2. …»); `None` si el texto no es un epígrafe."""
    match = CAPTION.match(text)
    if match is None:
        return None
    return CaptionKind.TABLE if match.group(1).lower() in _TABLE_WORDS else CaptionKind.FIGURE


# «Tabla 3 los contrasta…», «Tabla 5, que…»: sigue una oración, no el título de la tabla.
_SENTENCE_GOES_ON = re.compile(r"\s*[,;)]|\s+[a-záéíóúñ]")
MIN_PROSE_LINE_CHARS = 40  # más corto suele ser una celda de tabla, no un renglón de párrafo
_EXPECTS_A_NOUN = re.compile(
    r"\b(la|las|el|los|una?|en|de|del|y|e|o|u|a|al|ver|con|por|según|entre|cada|esta)$",
    re.IGNORECASE,
)


def find_caption(text: str, previous: str = "") -> re.Match[str] | None:
    """El epígrafe con el que empieza la línea, si lo hay.

    No lo es una mención en un párrafo que cayó justo al principio del renglón: se distingue por
    cómo termina el renglón anterior y cómo sigue la oración.
    """
    match = CAPTION.match(text)
    if match is None:
        return None
    previous = squash(previous)
    if len(previous) < MIN_PROSE_LINE_CHARS or "\n" in match.group():
        return match
    unfinished = not previous.endswith((".", "?", "!"))
    goes_on = _SENTENCE_GOES_ON.match(text[match.end() :])
    return None if _EXPECTS_A_NOUN.search(previous) or (unfinished and goes_on) else match


def strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def squash(text: str) -> str:
    """Espacios simples: los títulos leídos de una tabla traen huecos de más."""
    return " ".join(text.split())


def normalize(text: str) -> str:
    """Minúsculas, sin tildes ni signos, espacios simples: para comparar títulos."""
    plain = re.sub(r"[^a-z0-9 ]+", " ", strip_accents(text).lower())
    return re.sub(r"\s+", " ", plain).strip()
