import pytest

from textkit.durations import format_duration, parse_duration


def test_parse_days_and_all_units():
    assert parse_duration("1d2h3m4s") == 86400 + 7200 + 180 + 4


def test_parse_is_case_insensitive_and_allows_whitespace():
    assert parse_duration(" 1H 30M ") == 5400
    assert parse_duration("1 h 5 s") == 3605


def test_parse_accepts_units_in_any_order():
    assert parse_duration("30m1h") == 5400


def test_parse_rejects_empty_and_blank():
    with pytest.raises(ValueError):
        parse_duration("")
    with pytest.raises(ValueError):
        parse_duration("   ")


def test_parse_rejects_bare_number_and_garbage():
    with pytest.raises(ValueError):
        parse_duration("90")
    with pytest.raises(ValueError):
        parse_duration("1x")
    with pytest.raises(ValueError):
        parse_duration("1h abc")
    with pytest.raises(ValueError):
        parse_duration("h")


def test_parse_rejects_duplicate_units():
    with pytest.raises(ValueError):
        parse_duration("1h2h")


def test_parse_zero_values_allowed():
    assert parse_duration("0s") == 0
    assert parse_duration("0h5m") == 300


def test_format_zero_is_zero_seconds():
    assert format_duration(0) == "0s"


def test_format_omits_zero_units_and_uses_days():
    assert format_duration(86400 * 2 + 4) == "2d4s"
    assert format_duration(3600) == "1h"
    assert format_duration(61) == "1m1s"


def test_format_negative_rejected():
    with pytest.raises(ValueError):
        format_duration(-1)


def test_format_roundtrip():
    for secs in (1, 59, 60, 3599, 3600, 90061, 123456):
        assert parse_duration(format_duration(secs)) == secs
