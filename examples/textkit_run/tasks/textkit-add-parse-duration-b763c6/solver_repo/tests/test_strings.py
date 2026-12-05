import pytest

from textkit.strings import (camel_to_snake, is_palindrome, slugify, snake_to_camel,
                             truncate_words, word_frequencies)


def test_slugify_basic():
    assert slugify("Hello, World!") == "hello-world"


def test_slugify_collapses_runs_and_strips_edges():
    assert slugify("  --A   B__C--  ") == "a-b-c"


def test_slugify_keeps_digits():
    assert slugify("Python 3.12 rocks") == "python-3-12-rocks"


def test_slugify_max_length_truncates():
    assert slugify("hello world", max_length=5) == "hello"


def test_slugify_max_length_no_trailing_hyphen():
    assert slugify("hello world", max_length=6) == "hello"
    assert slugify("ab cd", max_length=3) == "ab"


def test_slugify_zero_means_unlimited():
    assert slugify("a b c d e f", max_length=0) == "a-b-c-d-e-f"


def test_slugify_empty():
    assert slugify("") == ""
    assert slugify("!!!") == ""


def test_camel_to_snake_variants():
    assert camel_to_snake("camelCase") == "camel_case"
    assert camel_to_snake("CamelCase") == "camel_case"
    assert camel_to_snake("already_snake") == "already_snake"


def test_camel_to_snake_acronyms_and_digits():
    assert camel_to_snake("HTTPServer") == "http_server"
    assert camel_to_snake("parseXML") == "parse_xml"
    assert camel_to_snake("version2Final") == "version2_final"


def test_snake_to_camel_default_and_pascal():
    assert snake_to_camel("my_var_name") == "myVarName"
    assert snake_to_camel("my_var_name", upper_first=True) == "MyVarName"


def test_snake_to_camel_ignores_empty_parts():
    assert snake_to_camel("__a__b__") == "aB"
    assert snake_to_camel("") == ""
    assert snake_to_camel("___") == ""


def test_snake_to_camel_normalizes_case():
    assert snake_to_camel("MY_VAR") == "myVar"


def test_truncate_words_no_truncation_when_short():
    assert truncate_words("a b c", 3) == "a b c"
    assert truncate_words("a b c", 10) == "a b c"


def test_truncate_words_appends_suffix():
    assert truncate_words("a b c d", 2) == "a b..."
    assert truncate_words("a b c d", 2, suffix="!") == "a b!"


def test_truncate_words_collapses_whitespace():
    assert truncate_words("a   b \n c", 5) == "a b c"


def test_truncate_words_zero_words():
    assert truncate_words("a b", 0) == "..."
    assert truncate_words("", 0) == ""


def test_truncate_words_negative_rejected():
    with pytest.raises(ValueError):
        truncate_words("a", -1)


def test_palindrome_true_cases():
    assert is_palindrome("A man, a plan, a canal: Panama") is True
    assert is_palindrome("") is True
    assert is_palindrome("x") is True


def test_palindrome_false_cases():
    assert is_palindrome("hello") is False
    assert is_palindrome("ab") is False


def test_word_frequencies_counts_case_insensitively():
    assert word_frequencies("The the THE cat") == {"the": 3, "cat": 1}


def test_word_frequencies_keeps_apostrophes_and_drops_digits():
    assert word_frequencies("don't stop 42 times") == {"don't": 1, "stop": 1, "times": 1}


def test_word_frequencies_empty():
    assert word_frequencies("") == {}
