def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    """Merges overlapping [start, end] intervals and returns them sorted."""
    if not intervals:
        return []

    for start, end in intervals:
        if start > end:
            raise ValueError("Interval start cannot be greater than end")

    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    merged = [list(sorted_intervals[0])]

    for start, end in sorted_intervals[1:]:
        if start <= merged[-1][1]:
            if end > merged[-1][1]:
                merged[-1][1] = end
        else:
            merged.append([start, end])

    return merged


def has_conflict(intervals: list[list[int]]) -> bool:
    """Returns True if any two [start, end] intervals strictly overlap."""
    if len(intervals) < 2:
        return False

    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    for i in range(1, len(sorted_intervals)):
        if sorted_intervals[i][0] < sorted_intervals[i - 1][1]:
            return True

    return False