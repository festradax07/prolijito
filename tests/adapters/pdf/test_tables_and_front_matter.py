"""Mejoras propias del medidor (ADR 0008), con páginas sintéticas."""

from collections.abc import Sequence

from prolijito.adapters.pdf.captions import measure_captions
from prolijito.adapters.pdf.poppler import Fragment, Line, Page
from prolijito.adapters.pdf.structure import scan_structure
from prolijito.adapters.pdf.typography import measure_line_spacing
from prolijito.domain import CaptionKind, Captions, FontUsage, LineSpacing, LineSpacingClass

BODY = FontUsage("Arial", 12.0, 90.0)
COLUMNS = (70, 220, 370)  # tres columnas alineadas, separadas por más de 25 pt


def fragment(top: float, left: float, text: str, *, size: float = 12) -> Fragment:
    return Fragment(top, left, len(text) * 5, size, size, "Arial", False, text)


def row(top: float, *cells: str) -> list[Fragment]:
    return [fragment(top, left, cell) for left, cell in zip(COLUMNS, cells, strict=False)]


def table(top: float, rows: int, *, step: float = 20) -> list[Fragment]:
    return [f for i in range(rows) for f in row(top + i * step, f"a{i}", f"b{i}", f"c{i}")]


def text(top: float, content: str, *, size: float = 12) -> list[Fragment]:
    return [fragment(top, 70, content, size=size)]


def page(number: int, *parts: Sequence[Fragment]) -> Page:
    return Page(number, 842, 595, tuple(f for part in parts for f in part), ())


def captions(*pages: Page) -> Captions:
    return measure_captions(pages, ["" for _ in pages], (), ())


def test_caption_below_its_table() -> None:
    result = captions(page(2, table(100, 4), text(190, "Tabla 1. Debajo"), text(240, "Párrafo.")))

    [caption] = result.items
    assert caption.below is True
    assert result.uncaptioned_tables == ()


def test_caption_above_its_table_counts_as_captioned() -> None:
    result = captions(page(2, text(80, "Tabla 1. Arriba"), table(100, 4)))

    [caption] = result.items
    assert caption.below is False
    assert result.uncaptioned_tables == ()


def test_caption_between_two_tables_belongs_to_the_nearest() -> None:
    """Tabla 2 termina, su epígrafe va debajo, y enseguida empieza la Tabla 3 con el suyo."""
    result = captions(
        page(
            8,
            table(80, 3),
            text(140, "Tabla 2. Debajo de la primera"),
            text(200, "Un párrafo entre las dos tablas."),
            table(260, 3),
            text(320, "Tabla 3. Debajo de la segunda"),
        )
    )

    assert [c.below for c in result.items] == [True, True]


def test_cells_with_several_lines_do_not_split_the_table() -> None:
    wrapped = [
        *row(100, "a", "b", "c"),
        *text(112, "sigue"),
        *text(124, "sigue"),
        *text(136, "sigue"),
    ]
    rows = [*wrapped, *row(160, "a", "b", "c"), *row(180, "a", "b", "c")]

    result = captions(page(2, rows, text(210, "Tabla 1. Una sola tabla")))

    assert result.detected_tables == 1
    assert result.uncaptioned_tables == ()


def test_table_continued_on_the_next_page_shares_its_caption() -> None:
    first = page(4, text(60, "Párrafo."), table(700, 4))  # termina al pie
    rest = page(5, table(60, 2), text(110, "Tabla 1. Al final de la continuación"))

    result = captions(first, rest)

    assert result.uncaptioned_tables == ()
    assert result.detected_tables == 1  # la continuación corta no cuenta como otra tabla


def test_uncaptioned_table_is_reported() -> None:
    result = captions(page(3, text(60, "Párrafo."), table(100, 4), text(300, "Otro párrafo.")))

    assert [t.page for t in result.uncaptioned_tables] == [3]


def test_justified_text_with_wide_gaps_is_not_a_table() -> None:
    def spaced(top: float, *lefts: float) -> list[Fragment]:
        return [fragment(top, left, "palabra") for left in lefts]

    lines = [*spaced(100, 70, 200, 330), *spaced(120, 70, 160, 300, 420), *spaced(140, 70, 250)]

    assert captions(page(8, lines)).detected_tables == 0


def test_appendix_numbering_is_its_own_series() -> None:
    result = captions(
        page(3, table(100, 3), text(170, "Tabla 1. Principal")),
        page(9, table(100, 3), text(170, "Tabla A1. Del apéndice")),
    )

    labels = [(c.kind, c.label) for c in result.items]
    assert labels == [(CaptionKind.TABLE, "1"), (CaptionKind.TABLE, "A1")]
    assert result.tables_consecutive


def test_cover_after_a_letter_and_front_matter_is_not_body() -> None:
    letter = page(1, *[text(80 + i * 20, "Texto de la carta " * 7) for i in range(30)])
    cover = page(2, text(200, "Título del informe", size=18), text(400, "Autor"))
    toc = page(3, text(80, "Índice", size=16))
    body = page(4, text(80, "1. Introducción", size=16))

    scan = scan_structure([letter, cover, toc, body], ["", "", "", ""], BODY)

    assert scan.structure.cover_page == 2
    assert scan.front_pages == {1, 2}
    titles = [h.text for h in scan.structure.toc_check.headings_without_entry]
    assert titles == ["1. Introducción"]  # el título de la carátula no se toma como cuerpo


def test_no_cover_before_the_index() -> None:
    letter = page(1, *[text(80 + i * 20, "Texto largo de la carta " * 6) for i in range(30)])
    toc = page(2, text(80, "Índice", size=16))

    assert scan_structure([letter, toc], ["", ""], BODY).structure.cover_page is None


def test_line_fragments_are_ordered_left_to_right() -> None:
    line: Line = page(1, [fragment(101.5, 50, "Hola "), fragment(100, 200, "mundo")]).lines[0]

    assert line.text == "Hola mundo"


def test_long_inner_cell_does_not_split_the_table() -> None:
    long_cell = [fragment(112 + i * 12, COLUMNS[2], "sigue la celda") for i in range(8)]
    rows = [*row(100, "a", "b", "c"), *long_cell, *table(220, 3)]

    result = captions(page(2, rows, text(280, "Tabla 1. Una sola tabla")))

    assert result.detected_tables == 1
    assert result.uncaptioned_tables == ()


def test_paragraphs_after_a_table_close_it() -> None:
    paragraphs = [f for i in range(6) for f in text(200 + i * 20, "Un párrafo cualquiera.")]

    result = captions(page(2, table(100, 4), paragraphs, table(400, 4)))

    assert result.detected_tables == 2


def test_table_ending_in_a_wrapped_cell_continues_on_the_next_page() -> None:
    wrapped = [fragment(772, COLUMNS[2], "sigue"), fragment(784, COLUMNS[2], "y termina")]
    footer = text(815, "Página 4 de 9")
    first = page(4, text(60, "Párrafo."), table(700, 4), wrapped, footer)
    middle = page(5, table(60, 37))
    last = page(6, table(60, 2), text(110, "Tabla 1. Tres páginas"))

    assert captions(first, middle, last).uncaptioned_tables == ()


def test_justified_bullets_are_not_a_table() -> None:
    def bullet(top: float, *lefts: float) -> list[Fragment]:
        dot = Fragment(top, 72, 5, 12, 12, "Arial", False, "\uf0b7")
        return [dot, *(fragment(top, left, "palabra") for left in (90, *lefts))]

    lines = [*bullet(100, 297, 478), *bullet(140, 213, 416), *bullet(180, 347, 520)]

    assert captions(page(8, lines)).detected_tables == 0


def test_mention_at_the_start_of_a_line_is_not_a_caption() -> None:
    result = captions(
        page(
            5,
            text(100, "Se corrigieron los pines que no coincidían entre el texto y la figura:"),
            text(120, "Tabla 5 y Figura 2). El resto del párrafo sigue igual que antes."),
        )
    )

    assert result.items == ()


def test_mention_inside_a_bullet_is_not_a_caption() -> None:
    dot = Fragment(100, 52, 5, 12, 12, "Arial", False, "\uf0b7")
    first = text(100, "Se corrigieron los pines (ya no hay discrepancia con la figura:")

    result = captions(page(5, [dot], first, text(120, "Tabla 5 y Figura 2).")))

    assert result.items == ()


def test_caption_after_a_cell_ending_in_a_preposition_is_a_caption() -> None:
    cell = fragment(160, COLUMNS[1], "una celda larga que termina justo en una preposición, a")
    result = captions(page(5, table(100, 3), [cell], text(185, "Tabla 4. Consumo", size=10)))

    assert [c.label for c in result.items] == ["4"]


def test_index_continued_on_the_next_page() -> None:
    def entry(name: str, number: int) -> str:
        return f"{name} {'.' * 40} {number}"

    tables = [entry(f"Tabla {n}. Título", n + 3) for n in range(1, 4)]
    pages = [
        page(1, text(200, "Título del informe", size=18)),
        page(2, text(80, "Índice de tablas", size=16), text(120, tables[0])),
        page(3, text(60, tables[1]), text(80, tables[2])),
        page(4, table(100, 3), text(170, "Tabla 1. Título")),
    ]
    texts = ["", f"Índice de tablas\n{tables[0]}", "\n".join(tables[1:]), "Tabla 1. Título"]

    scan = scan_structure(pages, texts, BODY)
    result = measure_captions(pages, texts, scan.index_pages, scan.entries)

    assert scan.index_pages == {2, 3}
    assert len(scan.entries) == 3
    assert [(c.page, c.in_index) for c in result.items] == [(4, True)]


def test_page_after_the_index_with_body_is_not_index() -> None:
    texts = ["", "Índice\n1. Introducción ........ 3", "1. Introducción\nTexto.\nTotal    12"]
    pages = [page(1), page(2, text(80, "Índice", size=16)), page(3, text(80, "Texto."))]

    assert scan_structure(pages, texts, BODY).index_pages == {2}


def test_index_entry_wrapped_in_two_lines_is_one_entry() -> None:
    index = (
        "Índice de figuras\n"
        "Figura 1. Esquema del sistema: procesos en la placa y en la computadora\n"
        "externa .............. 6\n"
        "Figura 2. Conexiones .............. 7"
    )
    pages = [page(1), page(2, text(80, "Índice de figuras", size=16))]

    entries = scan_structure(pages, ["", index], BODY).entries

    assert [(e.title, e.declared_page) for e in entries] == [
        ("Figura 1. Esquema del sistema: procesos en la placa y en la computadora externa", 6),
        ("Figura 2. Conexiones", 7),
    ]


def test_index_without_entries_is_empty() -> None:
    placeholder = "Índice\n(Clic derecho y elegir «Actualizar campos»)"
    pages = [page(1), page(2, text(80, "Índice", size=16))]

    structure = scan_structure(pages, ["", placeholder], BODY).structure

    assert (structure.toc.present, structure.toc.empty) == (True, True)
    assert not structure.figure_index.empty  # no está: falta, no está vacío


def test_short_lines_do_not_double_the_line_spacing() -> None:
    long_line = "Un renglón de cuerpo con más de cuarenta caracteres de texto."
    lines = [f for i in range(24) for f in text(80 + i * 20.5, long_line if i % 3 else "corto.")]

    spacing = measure_line_spacing([page(3, lines)], BODY)

    assert isinstance(spacing, LineSpacing)
    assert spacing.page_classes == {3: LineSpacingClass.ONE_AND_HALF}
