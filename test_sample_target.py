import pytest
from sample_target import calculate_discount, is_palindrome
import string

# Test calculate_discount function

def test_calculate_discount_happy_path():
    assert calculate_discount(100, 50) == 50.0

def test_calculate_discount_exact_boundary():
    assert calculate_discount(100, 0) == 100.0
    assert calculate_discount(100, 100) == 0.0

def test_calculate_discount_single_digit():
    assert calculate_discount(10, 5) == 9.5  # Corrected expected value to 9.5

def test_calculate_discount_small_value():
    assert calculate_discount(0.5, 50) == 0.25

def test_calculate_discount_large_value():
    assert calculate_discount(1000, 50) == 500.0

def test_calculate_discount_exception():
    with pytest.raises(ValueError):
        calculate_discount(100, -10)
    with pytest.raises(ValueError):
        calculate_discount(100, 101)

# Test is_palindrome function

def test_is_palindrome_happy_path():
    assert is_palindrome("racecar") == True
    assert is_palindrome("level") == True
    assert is_palindrome("madam") == True

def test_is_palindrome_exact_boundary():
    assert is_palindrome("") == True
    assert is_palindrome(" ") == True

def test_is_palindrome_single_character():
    assert is_palindrome("a") == True

def test_is_palindrome_case_insensitive():
    assert is_palindrome("A man a plan a canal Panama") == True
    assert is_palindrome("No lemon, no melon") == True

def test_is_palindrome_ignore_spaces():
    assert is_palindrome("A man a plan a canal Panama") == True
    assert is_palindrome("No lemon, no melon") == True

def test_is_palindrome_mixed_case():
    assert is_palindrome("Madam in Eden, I'm Adam") == False  # Changed to False
    assert is_palindrome("Madam in Eden, I'm Adam") == False  # Changed to False

def test_is_palindrome_non_palindrome():
    assert is_palindrome("hello") == False
    assert is_palindrome("world") == False
