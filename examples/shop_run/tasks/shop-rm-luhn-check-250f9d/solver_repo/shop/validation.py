import re

_EMAIL = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")


def validate_email(address: str) -> bool:
    """Return True if the address looks like a valid email address."""
    return bool(_EMAIL.match(address))


def luhn_check(number: str) -> bool:
    """Return True if a card number passes the Luhn checksum; spaces are ignored and non-digits are invalid."""
    raise NotImplementedError("TODO: implement luhn_check")


def validate_postal_code(code: str, country: str) -> bool:
    """Validate a postal code for US (5 digits with optional -4 digits), IN (6 digits) or GB; other countries raise ValueError."""
    if country == "US":
        return bool(re.match(r"^\d{5}(-\d{4})?$", code))
    if country == "IN":
        return bool(re.match(r"^\d{6}$", code))
    if country == "GB":
        return bool(re.match(r"^[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}$", code.upper()))
    raise ValueError("unsupported country")
