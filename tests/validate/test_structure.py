from dataclasses import replace

import pytest

from prolijito.domain import (
    Caption,
    CaptionKind,
    Captions,
    Heading,
    Requirement,
    Section,
    Severity,
    StructureRequirements,
    TocCheck,
)
from prolijito.validate import evaluate
from tests.builders import ABSENT, a_document, a_profile, a_structure

FIGURE = Caption(CaptionKind.FIGURE, 1, 3, "Figura 1", below=True, text_references=1, in_index=True)
TABLE = Caption(CaptionKind.TABLE, 1, 4, "Tabla 1", below=True, text_references=1, in_index=True)


def test_est01_without_cover() -> None:
    [violation] = evaluate(a_document(structure=a_structure(cover_page=None)), a_profile())

    assert (violation.rule_id, violation.page) == ("EST-01", 1)
    assert "No se encontró una carátula" in violation.message


def test_est01_cover_after_the_allowed_page() -> None:
    [violation] = evaluate(a_document(structure=a_structure(cover_page=2)), a_profile())

    assert (violation.rule_id, violation.page, violation.measured) == ("EST-01", 2, "página 2")
    assert violation.expected == "carátula sola en la página 1"


def test_est01_cover_page_comes_from_the_profile() -> None:
    profile = a_profile()
    profile = replace(profile, structure=replace(profile.structure, cover_max_page=2))

    assert evaluate(a_document(structure=a_structure(cover_page=2)), profile) == ()


def test_optional_section_message_has_no_article() -> None:
    [violation] = evaluate(a_document(structure=a_structure(appendix=ABSENT)), a_profile())

    assert violation.message == "No hay anexo (es opcional)."


@pytest.mark.parametrize(("rule_id", "field"), [("EST-02", "toc"), ("EST-05", "bibliography")])
def test_required_section_missing(rule_id: str, field: str) -> None:
    doc = a_document(structure=a_structure(**{field: ABSENT}))

    [violation] = evaluate(doc, a_profile())

    assert (violation.rule_id, violation.severity) == (rule_id, Severity.ERROR)


@pytest.mark.parametrize(
    ("rule_id", "field", "captions"),
    [
        ("EST-03", "figure_index", Captions(items=(FIGURE,))),
        ("EST-04", "table_index", Captions(items=(TABLE,))),
    ],
)
def test_index_required_when_document_has_content(
    rule_id: str, field: str, captions: Captions
) -> None:
    doc = a_document(structure=a_structure(**{field: ABSENT}), captions=captions)

    assert [v.rule_id for v in evaluate(doc, a_profile())] == [rule_id]


def test_indexes_not_required_without_figures_or_tables() -> None:
    doc = a_document(structure=a_structure(figure_index=ABSENT, table_index=ABSENT))

    assert evaluate(doc, a_profile()) == ()


def test_est06_missing_optional_appendix_is_info() -> None:
    [violation] = evaluate(a_document(structure=a_structure(appendix=ABSENT)), a_profile())

    assert (violation.rule_id, violation.severity) == ("EST-06", Severity.INFO)


def test_not_required_section_is_silent() -> None:
    not_required = Requirement.NOT_REQUIRED
    profile = a_profile(
        structure=StructureRequirements(
            cover=not_required,
            toc=not_required,
            figure_index=not_required,
            table_index=not_required,
            bibliography=not_required,
            appendix=not_required,
        )
    )
    doc = a_document(structure=a_structure(cover_page=None, toc=ABSENT, appendix=ABSENT))

    assert evaluate(doc, profile) == ()


EMPTY = Section(present=True, pages=(2,), empty=True)


@pytest.mark.parametrize(
    ("rule_id", "field", "captions"),
    [
        ("EST-02", "toc", Captions()),
        ("EST-03", "figure_index", Captions(items=(replace(FIGURE, in_index=False),))),
        ("EST-04", "table_index", Captions(items=(replace(TABLE, in_index=False),))),
    ],
)
def test_empty_index_is_a_single_error(rule_id: str, field: str, captions: Captions) -> None:
    doc = a_document(structure=a_structure(**{field: EMPTY}), captions=captions)

    [violation] = evaluate(doc, a_profile())

    assert (violation.rule_id, violation.severity, violation.page) == (rule_id, Severity.ERROR, 2)
    assert "vacío" in violation.message


@pytest.mark.parametrize("toc", [ABSENT, EMPTY])
def test_without_a_usable_index_headings_are_not_listed(toc: Section) -> None:
    check = TocCheck(headings_without_entry=(Heading(3, "1. Introducción"),))
    doc = a_document(structure=a_structure(toc=toc, toc_check=check))

    assert [v.rule_id for v in evaluate(doc, a_profile())] == ["EST-02"]


def test_empty_index_severity_follows_the_requirement() -> None:
    doc = a_document(structure=a_structure(toc=EMPTY))

    def with_toc(requirement: Requirement) -> list[Severity]:
        profile = a_profile()
        profile = replace(profile, structure=replace(profile.structure, toc=requirement))
        return [v.severity for v in evaluate(doc, profile)]

    assert with_toc(Requirement.OPTIONAL) == [Severity.REVIEW]
    assert with_toc(Requirement.NOT_REQUIRED) == []
