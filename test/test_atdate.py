from datetime import datetime

import pytest
from freezegun import freeze_time

import atdate


def test_at_date_has_parse_attribute() -> None:
    assert hasattr(atdate, "parse")


def test_at_date_has_atdateparser_attribute() -> None:
    assert hasattr(atdate, "AtDateParser")


def test_parse_return_datetime_object() -> None:
    test_string = "noon"
    result = atdate.parse(test_string)
    assert isinstance(result, datetime)


@pytest.mark.parametrize("expression", ["1401", "14:01", "0201 pm", "02:01 pm"])
@pytest.mark.parametrize(
    "now, expected",
    [
        ("2000-07-02 03:04:05", datetime(2000, 7, 2, 14, 1)),
        ("2000-07-02 15:00:00", datetime(2000, 7, 3, 14, 1)),
        ("2000-01-31 15:00:00", datetime(2000, 2, 1, 14, 1)),
        ("2000-02-28 15:00:00", datetime(2000, 2, 29, 14, 1)),
        ("2000-02-29 15:00:00", datetime(2000, 3, 1, 14, 1)),
        ("2000-12-31 15:00:00", datetime(2001, 1, 1, 14, 1)),
    ],
)
def test_wallclock(expression: str, now: str, expected: datetime) -> None:
    """Check each clock notation before and after its daily occurrence."""
    with freeze_time(now):
        assert atdate.parse(expression) == expected


@pytest.mark.parametrize(
    "expression, now, expected",
    [
        ("noon", "2000-01-02 03:04:05", datetime(2000, 1, 2, 12)),
        ("noon", "2000-01-02 13:04:05", datetime(2000, 1, 3, 12)),
        ("noon", "2000-01-31 13:04:05", datetime(2000, 2, 1, 12)),
        ("noon", "2000-12-31 13:04:05", datetime(2001, 1, 1, 12)),
        ("midnight", "2000-01-02 03:04:05", datetime(2000, 1, 3)),
        ("midnight", "2000-01-31 13:04:05", datetime(2000, 2, 1)),
        ("midnight", "2000-12-31 13:04:05", datetime(2001, 1, 1)),
    ],
)
def test_named_time(expression: str, now: str, expected: datetime) -> None:
    """Check noon and midnight across calendar boundaries."""
    with freeze_time(now):
        assert atdate.parse(expression) == expected


@pytest.mark.parametrize(
    "expression, now, expected",
    [
        ("now", "2000-01-02 03:04:05", datetime(2000, 1, 2, 3, 4, 5)),
        ("now next minute", "2000-01-02 03:04:05", datetime(2000, 1, 2, 3, 5, 5)),
        ("now next minutes", "2000-01-02 03:04:05", datetime(2000, 1, 2, 3, 5, 5)),
        ("now next minute", "2000-01-02 03:59:05", datetime(2000, 1, 2, 4, 0, 5)),
        ("now next minute", "2000-01-02 23:59:05", datetime(2000, 1, 3, 0, 0, 5)),
        ("now next minute", "2000-01-31 23:59:05", datetime(2000, 2, 1, 0, 0, 5)),
        ("now next minute", "2000-12-31 23:59:05", datetime(2001, 1, 1, 0, 0, 5)),
        ("now next hour", "2000-01-02 03:04:05", datetime(2000, 1, 2, 4, 4, 5)),
        ("now next day", "2000-01-02 03:04:05", datetime(2000, 1, 3, 3, 4, 5)),
        ("now next week", "2000-01-02 03:04:05", datetime(2000, 1, 9, 3, 4, 5)),
        ("now next month", "2000-01-02 03:04:05", datetime(2000, 2, 2, 3, 4, 5)),
        ("now next year", "2000-01-02 03:04:05", datetime(2001, 1, 2, 3, 4, 5)),
        ("next month", "2000-07-02 03:04:05", datetime(2000, 8, 2, 3, 4, 5)),
        ("+1days", "2000-07-02 03:04:05", datetime(2000, 7, 3, 3, 4, 5)),
        ("14:01 +1days", "2000-12-31 15:00:00", datetime(2001, 1, 2, 14, 1)),
    ],
)
def test_relative_time(expression: str, now: str, expected: datetime) -> None:
    """Check increments with and without an explicit starting time."""
    with freeze_time(now):
        assert atdate.parse(expression) == expected


@pytest.mark.parametrize(
    "expression, now, expected",
    [
        ("05/20", "2000-01-02 03:04:05", datetime(2000, 5, 20, 3, 4, 5)),
        ("May 20", "2000-01-02 03:04:05", datetime(2000, 5, 20, 3, 4, 5)),
        ("05/20/2003", "2000-01-02 03:04:05", datetime(2003, 5, 20, 3, 4, 5)),
        ("20.05", "2000-01-02 03:04:05", datetime(2000, 5, 20, 3, 4, 5)),
        ("20.05.2003", "2000-01-02 03:04:05", datetime(2003, 5, 20, 3, 4, 5)),
        ("14:01 01.01", "2000-12-31 15:00:00", datetime(2001, 1, 1, 14, 1)),
        ("14:01 01/01", "2000-12-31 15:00:00", datetime(2001, 1, 1, 14, 1)),
        ("14:01 January 1", "2000-12-31 15:00:00", datetime(2001, 1, 1, 14, 1)),
        ("02.07.2000 +1days", "2000-07-02 03:04:05", datetime(2000, 7, 3, 3, 4, 5)),
        ("2011-09-22", "2000-07-02 03:04:05", datetime(2011, 9, 22, 3, 4, 5)),
        ("12:24 01.02.2011", "2000-07-02 03:04:05", datetime(2011, 2, 1, 12, 24)),
        ("2011-09-22T11:44", "2000-07-02 03:04:05", datetime(2011, 9, 22, 11, 44)),
        ("2011-09-22 11:44", "2000-07-02 03:04:05", datetime(2011, 9, 22, 11, 44)),
    ],
)
def test_date_formats(expression: str, now: str, expected: datetime) -> None:
    """Check date formats and the time inherited by date-only expressions."""
    with freeze_time(now):
        assert atdate.parse(expression) == expected
