import pytest

from shop.validation import luhn_check, validate_email, validate_postal_code


@pytest.mark.parametrize("addr", ["a@b.co", "john.doe+tag@example.com", "x_y@sub.domain.org"])
def test_email_accepts_valid(addr):
    assert validate_email(addr) is True


@pytest.mark.parametrize("addr", ["", "plain", "a@b", "@b.com", "a@.com", "a b@c.com", "a@b.c"])
def test_email_rejects_invalid(addr):
    assert validate_email(addr) is False


def test_luhn_valid_numbers():
    assert luhn_check("4539 1488 0343 6467") is True
    assert luhn_check("79927398713") is True


def test_luhn_invalid_numbers():
    assert luhn_check("79927398710") is False
    assert luhn_check("1234567890123456") is False


def test_luhn_rejects_non_digits_and_short_input():
    assert luhn_check("abcd") is False
    assert luhn_check("7") is False
    assert luhn_check("") is False
    assert luhn_check("4539-1488") is False


def test_luhn_two_digit_edge():
    assert luhn_check("18") is True
    assert luhn_check("19") is False


def test_postal_us():
    assert validate_postal_code("12345", "US") is True
    assert validate_postal_code("12345-6789", "US") is True
    assert validate_postal_code("1234", "US") is False
    assert validate_postal_code("12345-678", "US") is False
    assert validate_postal_code("a12345", "US") is False


def test_postal_india():
    assert validate_postal_code("600001", "IN") is True
    assert validate_postal_code("60001", "IN") is False
    assert validate_postal_code("6000011", "IN") is False


def test_postal_gb_case_insensitive():
    assert validate_postal_code("SW1A 1AA", "GB") is True
    assert validate_postal_code("sw1a1aa", "GB") is True
    assert validate_postal_code("M1 1AE", "GB") is True
    assert validate_postal_code("12345", "GB") is False


def test_postal_unsupported_country():
    with pytest.raises(ValueError):
        validate_postal_code("12345", "FR")
