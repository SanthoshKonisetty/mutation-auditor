from _audit_order_engine import calculate_shipping, validate_promo_code

def test_calculate_shipping():
    # Test cases for calculate_shipping
    assert calculate_shipping(10.0, 200.0, False) == 25.0
    assert calculate_shipping(15.0, 500.0, True) == 37.5
    assert calculate_shipping(25.0, 1000.0, False) == 45.0
    assert calculate_shipping(20.0, 150.0, True) == 42.5
    assert calculate_shipping(0.0, 0.0, False) == 5.0
    assert calculate_shipping(1.0, 1.0, True) == 6.75

def test_validate_promo_code():
    # Test cases for validate_promo_code
    assert validate_promo_code("VIP50", 200.0, "GOLD") == 150.0
    assert validate_promo_code("SAVE10", 50.0, "SILVER") == 45.0
    assert validate_promo_code("SAVE10", 30.0, "GOLD") == 30.0
    assert validate_promo_code("SAVE10", 60.0, "GOLD") == 54.0
    assert validate_promo_code("", 200.0, "GOLD") == 200.0
    assert validate_promo_code("A123", 200.0, "GOLD") == 200.0
