from textkit.durations import format_duration, parse_duration


def test_parse_simple_units():
    assert parse_duration("45s") == 45
    assert parse_duration("2m") == 120


def test_parse_combined_units():
    assert parse_duration("1h30m") == 5400


def test_format_combined_units():
    assert format_duration(5400) == "1h30m"
