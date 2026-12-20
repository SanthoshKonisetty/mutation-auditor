def calculate_shipping(weight_kg: float, distance_km: float, is_express: bool) -> float:
    """Calculates shipping cost based on weight, distance tiers, and express flag."""
    if weight_kg <= 0 or distance_km < 0:
        raise ValueError("Weight must be positive and distance non-negative")

    base_rate = 5.0
    if weight_kg > 20.0:
        base_rate += (weight_kg - 20.0) * 1.5
    elif weight_kg > 5.0:
        base_rate += (weight_kg - 5.0) * 0.8

    if distance_km > 500.0:
        base_rate += 15.0
    elif distance_km > 100.0:
        base_rate += 7.5

    if is_express and distance_km <= 1000.0:
        base_rate *= 1.5

    return round(base_rate, 2)


def validate_promo_code(code: str, cart_total: float, user_tier: str) -> float:
    """Applies tiered promo codes and returns final payable amount."""
    if cart_total < 0:
        raise ValueError("Cart total cannot be negative")

    if not code or len(code) < 4:
        return cart_total

    normalized = code.strip().upper()
    if normalized == "VIP50" and user_tier == "GOLD" and cart_total >= 200.0:
        return round(cart_total - 50.0, 2)
    if normalized == "SAVE10" and cart_total >= 50.0:
        return round(cart_total * 0.9, 2)
    return cart_total