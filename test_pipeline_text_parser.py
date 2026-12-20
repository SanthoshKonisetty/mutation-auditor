import pytest
from _audit_text_parser import parse_key_values, is_valid_username

def test_parse_key_values_standard_happy_path():
    raw = 'key1=value1;key2=value2;key3=value3'
    expected = {'key1': 'value1', 'key2': 'value2', 'key3': 'value3'}
    assert parse_key_values(raw) == expected

def test_parse_key_values_empty_input():
    expected = {}
    assert parse_key_values('') == expected

def test_parse_key_values_single_empty_pair():
    raw = ';'
    expected = {}
    assert parse_key_values(raw) == expected

def test_parse_key_values_single_pair():
    raw = 'key=value'
    expected = {'key': 'value'}
    assert parse_key_values(raw) == expected

def test_parse_key_values_with_multiple_empty_pairs():
    raw = ';;key1=value1;key2=value2;;'
    expected = {'key1': 'value1', 'key2': 'value2'}
    assert parse_key_values(raw) == expected

def test_parse_key_values_with_extra_spaces():
    raw = '  key1  =  value1;  key2  =  value2  '
    expected = {'key1': 'value1', 'key2': 'value2'}
    assert parse_key_values(raw) == expected

def test_parse_key_values_with_invalid_pair():
    raw = 'key1=value1;key2=value2;key3'
    with pytest.raises(ValueError):
        parse_key_values(raw)

def test_parse_key_values_with_invalid_key():
    raw = 'key1=value1;=value2;key3=value3'
    with pytest.raises(ValueError):
        parse_key_values(raw)

def test_parse_key_values_with_empty_key():
    raw = 'key1=value1;=value2;key3=value3'
    with pytest.raises(ValueError):
        parse_key_values(raw)

def test_is_valid_username_valid_username():
    assert is_valid_username('user123') == True

def test_is_valid_username_invalid_start():
    assert is_valid_username('1user123') == False
    assert is_valid_username('user123!') == False

def test_kill_mutant_boolop_at_line_3():
    raw = ';'
    expected_output = {}
    assert parse_key_values(raw) == expected_output, 'Test failed for input: {}; Expected: {}, Got: {}'.format(raw, expected_output, parse_key_values(raw))

def test_kill_mutant_boolop_at_line_27():
    raw = '=value'
    with pytest.raises(ValueError):
        parse_key_values(raw)

def test_kill_mutant_bool_const_at_line_26():
    raw = 'key='
    expected_output = {'key': ''}
    assert parse_key_values(raw) == expected_output, 'Test failed for input: {}; Expected: {}, Got: {}'.format(raw, expected_output, parse_key_values(raw))

def test_kill_mutant_cmp_at_line_27():
    raw = '=value;='
    with pytest.raises(ValueError):
        parse_key_values(raw)

def test_kill_mutant_is_valid_username_boundary():
    username = '_user'
    result = is_valid_username(username)
    assert not result, 'Invalid user with boundary length should be False'
