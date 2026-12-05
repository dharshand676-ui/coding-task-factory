import pytest

from textkit.sequences import chunk, flatten, rolling_window, unique_ordered


def test_chunk_even_and_uneven():
    assert chunk([1, 2, 3, 4], 2) == [[1, 2], [3, 4]]
    assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]


def test_chunk_larger_than_input_and_empty():
    assert chunk([1, 2], 5) == [[1, 2]]
    assert chunk([], 3) == []


def test_chunk_works_on_strings_and_tuples():
    assert chunk("abcde", 2) == [["a", "b"], ["c", "d"], ["e"]]
    assert chunk((1, 2, 3), 3) == [[1, 2, 3]]


def test_chunk_rejects_bad_size():
    with pytest.raises(ValueError):
        chunk([1], 0)
    with pytest.raises(ValueError):
        chunk([1], -1)


def test_flatten_one_level_by_default():
    assert flatten([1, [2, [3]], (4,)]) == [1, 2, [3], 4]


def test_flatten_depth_levels():
    nested = [1, [2, [3, [4]]]]
    assert flatten(nested, depth=0) == [1, [2, [3, [4]]]]
    assert flatten(nested, depth=2) == [1, 2, 3, [4]]


def test_flatten_negative_depth_is_full():
    assert flatten([1, [2, [3, [4, (5,)]]]], depth=-1) == [1, 2, 3, 4, 5]


def test_flatten_does_not_split_strings():
    assert flatten(["ab", ["cd"]], depth=-1) == ["ab", "cd"]


def test_unique_ordered_keeps_first_occurrence():
    assert unique_ordered([3, 1, 3, 2, 1]) == [3, 1, 2]
    assert unique_ordered([]) == []


def test_unique_ordered_strings():
    assert unique_ordered("mississippi") == ["m", "i", "s", "p"]


def test_rolling_window_basic():
    assert rolling_window([1, 2, 3, 4], 2) == [[1, 2], [2, 3], [3, 4]]
    assert rolling_window([1, 2, 3], 3) == [[1, 2, 3]]


def test_rolling_window_too_short_yields_nothing():
    assert rolling_window([1, 2], 3) == []
    assert rolling_window([], 1) == []


def test_rolling_window_size_one():
    assert rolling_window("abc", 1) == [["a"], ["b"], ["c"]]


def test_rolling_window_rejects_bad_size():
    with pytest.raises(ValueError):
        rolling_window([1], 0)
