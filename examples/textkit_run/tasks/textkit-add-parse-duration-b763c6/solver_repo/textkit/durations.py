import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}


def parse_duration(text):
    """Parse text such as '1h30m' into a number of seconds."""
    raise NotImplementedError("TODO: implement parse_duration")


def format_duration(seconds):
    """Format a number of seconds as compact text such as '1h30m'."""
    raise NotImplementedError("TODO: implement format_duration")
