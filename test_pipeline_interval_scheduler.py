import pytest
from _audit_interval_scheduler import *

def test_merge_intervals_happy_path():
    intervals = [[1, 3], [2, 4], [5, 6]]
    expected = [[1, 4], [5, 6]]
    assert merge_intervals(intervals) == expected

def test_merge_intervals_single_interval():
    intervals = [[1, 1]]
    expected = [[1, 1]]
    assert merge_intervals(intervals) == expected

def test_merge_intervals_same_start():
    intervals = [[1, 3], [1, 4], [1, 6]]
    expected = [[1, 6]]
    assert merge_intervals(intervals) == expected

def test_merge_intervals_same_end():
    intervals = [[1, 4], [2, 2], [3, 4]]
    expected = [[1, 4]]
    assert merge_intervals(intervals) == expected

def test_merge_intervals_no_overlap():
    intervals = [[1, 2], [3, 4], [5, 6]]
    expected = [[1, 2], [3, 4], [5, 6]]
    assert merge_intervals(intervals) == expected

def test_merge_intervals_empty_list():
    intervals = []
    expected = []
    assert merge_intervals(intervals) == expected

def test_merge_intervals_single_element():
    intervals = [[1, 1]]
    expected = [[1, 1]]
    assert merge_intervals(intervals) == expected

def test_merge_intervals_single_element_overlap():
    intervals = [[1, 2], [2, 2]]
    expected = [[1, 2]]
    assert merge_intervals(intervals) == expected

def test_merge_intervals_single_element_no_overlap():
    intervals = [[1, 2], [3, 4]]
    expected = [[1, 2], [3, 4]]
    assert merge_intervals(intervals) == expected

def test_merge_intervals_single_element_equal_overlap():
    intervals = [[1, 2], [2, 2], [2, 2]]
    expected = [[1, 2]]
    assert merge_intervals(intervals) == expected

def test_merge_intervals_start_greater_end():
    with pytest.raises(ValueError):
        merge_intervals([[3, 1]])

def test_has_conflict_no_conflict():
    intervals = [[1, 2], [3, 4], [5, 6]]
    assert not has_conflict(intervals)

def test_has_conflict_single_interval():
    intervals = [[1, 1]]
    assert not has_conflict(intervals)

def test_has_conflict_overlapping():
    intervals = [[1, 3], [2, 4]]
    assert has_conflict(intervals)

def test_has_conflict_no_intervals():
    intervals = []
    assert not has_conflict(intervals)

def test_has_conflict_single_element():
    intervals = [[1, 1]]
    assert not has_conflict(intervals)

def test_has_conflict_single_element_overlap():
    intervals = [[1, 2], [2, 2]]
    assert not has_conflict(intervals)

def test_has_conflict_single_element_no_overlap():
    intervals = [[1, 2], [3, 4]]
    assert not has_conflict(intervals)

def test_has_conflict_single_element_equal_overlap():
    intervals = [[1, 2], [2, 2], [2, 2]]
    assert not has_conflict(intervals)
