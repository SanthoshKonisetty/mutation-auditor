def parse_key_values(raw: str) -> dict[str, str]:
    """Parses semicolon-separated key=value pairs into a dictionary."""
    if not raw or not raw.strip():
        return {}

    result = {}
    for pair in raw.split(";"):
        pair = pair.strip()
        if not pair:
            continue
        if "=" not in pair:
            raise ValueError(f"Invalid pair format: {pair}")
        key, val = pair.split("=", 1)
        key = key.strip()
        val = val.strip()
        if not key:
            raise ValueError("Key cannot be empty")
        result[key] = val

    return result


def is_valid_username(username: str) -> bool:
    """Validates username: 3-16 chars, starts with a letter, alphanumeric or underscore."""
    if not username:
        return False
    if len(username) < 3 or len(username) > 16:
        return False
    if not username[0].isalpha():
        return False

    for ch in username:
        if not (ch.isalnum() or ch == "_"):
            return False

    return True