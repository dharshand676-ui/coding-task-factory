def chunk(seq, size):
    """Split a sequence into lists of at most size items; size must be positive."""
    if size <= 0:
        raise ValueError("size must be positive")
    return [list(seq[i:i + size]) for i in range(0, len(seq), size)]


def flatten(nested, depth=1):
    """Flatten nested lists and tuples by depth levels; a negative depth flattens completely."""
    result = []
    for item in nested:
        if isinstance(item, (list, tuple)) and depth != 0:
            result.extend(flatten(item, depth - 1))
        else:
            result.append(item)
    return result


def unique_ordered(items):
    """Return the items with duplicates removed, keeping the first occurrence order."""
    seen = set()
    out = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def rolling_window(seq, size):
    """Return all consecutive windows of the given size as lists; size must be positive and larger sequences than size yield nothing."""
    if size <= 0:
        raise ValueError("size must be positive")
    return [list(seq[i:i + size]) for i in range(len(seq) - size + 1)]
