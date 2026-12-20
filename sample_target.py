def calculate_discount(price: float, percent: float) -> float:
    """Calculates the discounted price given an original price and discount percentage."""
    if percent < 0 or percent > 100:
        raise ValueError("Invalid discount percentage")
    return price * (1 - percent / 100)

def is_palindrome(text: str) -> bool:
    """Checks if a string reads the same forwards and backwards, ignoring case."""
    cleaned = text.lower().replace(" ", "")
    return cleaned == cleaned[::-1]