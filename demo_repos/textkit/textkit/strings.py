import re


def slugify(text: str, max_length: int = 0) -> str:
    """Lowercase text, replace runs of non-alphanumeric characters with a single hyphen, strip leading and trailing hyphens, and truncate to max_length (0 means unlimited) without leaving a trailing hyphen."""
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if max_length > 0:
        slug = slug[:max_length].rstrip("-")
    return slug


def camel_to_snake(name: str) -> str:
    """Convert CamelCase or camelCase identifiers to snake_case, keeping acronyms together."""
    first = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", first).lower()


def snake_to_camel(name: str, upper_first: bool = False) -> str:
    """Convert snake_case to camelCase, or PascalCase when upper_first is set; empty parts are ignored."""
    parts = [p for p in name.split("_") if p]
    if not parts:
        return ""
    head = parts[0].capitalize() if upper_first else parts[0].lower()
    return head + "".join(p.capitalize() for p in parts[1:])


def truncate_words(text: str, max_words: int, suffix: str = "...") -> str:
    """Keep at most max_words words, collapsing whitespace, and append the suffix only when words were dropped."""
    if max_words < 0:
        raise ValueError("max_words must not be negative")
    words = text.split()
    if len(words) <= max_words:
        return " ".join(words)
    return " ".join(words[:max_words]) + suffix


def is_palindrome(text: str) -> bool:
    """Return True if text reads the same backwards, ignoring case and non-alphanumeric characters."""
    cleaned = [c.lower() for c in text if c.isalnum()]
    return cleaned == cleaned[::-1]


def word_frequencies(text: str) -> dict:
    """Count lowercase words (letters and apostrophes only) and return a dict from word to count."""
    counts = {}
    for word in re.findall(r"[a-z']+", text.lower()):
        counts[word] = counts.get(word, 0) + 1
    return counts
