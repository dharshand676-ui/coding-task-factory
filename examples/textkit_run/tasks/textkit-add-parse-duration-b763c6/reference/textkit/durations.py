import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}


def parse_duration(text):
    """Parse text such as '1h30m' into a number of seconds."""
    cleaned = text.strip().lower()
    if not cleaned:
        raise ValueError("empty duration")
    if not re.fullmatch(r"(\s*\d+\s*[dhms])+\s*", cleaned):
        raise ValueError("invalid duration")
    seen = set()
    total = 0
    for number, unit in re.findall(r"(\d+)\s*([dhms])", cleaned):
        if unit in seen:
            raise ValueError("duplicate unit")
        seen.add(unit)
        total += int(number) * _UNITS[unit]
    return total


def format_duration(seconds):
    """Format a number of seconds as compact text such as '1h30m'."""
    if seconds < 0:
        raise ValueError("seconds must not be negative")
    if seconds == 0:
        return "0s"
    parts = []
    for unit in ("d", "h", "m", "s"):
        qty, seconds = divmod(seconds, _UNITS[unit])
        if qty:
            parts.append(f"{qty}{unit}")
    return "".join(parts)
