"""Coding answers for the Wipro AI/ML interview set (Q17-Q19). Standard library only.

  uv run coding.py
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any


def second_largest_distinct(nums: list[float]) -> float | None:
    """Second largest *distinct* value, or None if it does not exist. One pass, O(n) time, O(1) space."""
    first = second = None
    for x in nums:
        if first is None or x > first:
            if x != first:
                second = first
            first = x
        elif x != first and (second is None or x > second):
            second = x
    return second


def second_largest_sorted(nums: list[float]) -> float | None:
    """Same result via sorting unique values. O(n log n) time, O(n) space."""
    unique = sorted(set(nums), reverse=True)
    return unique[1] if len(unique) > 1 else None


def second_largest_with_duplicates(nums: list[float]) -> float | None:
    """Second element after sorting descending, counting duplicates: [5, 5, 3] -> 5."""
    if len(nums) < 2:
        return None
    return sorted(nums, reverse=True)[1]


def flatten_recursive(items: Iterable[Any]) -> list[Any]:
    """Flatten arbitrarily nested lists/tuples. Strings and bytes are kept as single values.

    Recursion depth grows with nesting depth; very deep nesting raises RecursionError.
    """
    out: list[Any] = []
    for item in items:
        if isinstance(item, (list, tuple)):
            out.extend(flatten_recursive(item))
        else:
            out.append(item)
    return out


def flatten_iterative(items: Iterable[Any]) -> list[Any]:
    """Same result with an explicit stack, so nesting depth is limited only by memory."""
    out: list[Any] = []
    stack = list(items)[::-1]
    while stack:
        item = stack.pop()
        if isinstance(item, (list, tuple)):
            stack.extend(list(item)[::-1])
        else:
            out.append(item)
    return out


def maximum_builtin(nums: list[float]) -> float:
    """Built-in max(); raises ValueError on an empty list."""
    return max(nums)


def maximum_loop(nums: list[float]) -> float:
    """Manual loop, O(n) time, O(1) space; raises ValueError on an empty list."""
    if not nums:
        raise ValueError("maximum of an empty list")
    best = nums[0]
    for x in nums[1:]:
        if x > best:
            best = x
    return best


def main() -> None:
    for nums in ([3, 5, 1, 5, 2], [5, 5, 3], [7], [], [-4, -1, -9]):
        print(f"second largest distinct {nums}: {second_largest_distinct(nums)}; "
              f"with duplicates: {second_largest_with_duplicates(nums)}")
    nested = [1, [2, [3, [4, 5]], 6], (7, [8]), "ab"]
    print("flatten recursive:", flatten_recursive(nested))
    print("flatten iterative:", flatten_iterative(nested))
    for nums in ([3, 9, 2], [-8, -3, -5]):
        print(f"max {nums}: builtin {maximum_builtin(nums)}, loop {maximum_loop(nums)}")


if __name__ == "__main__":
    main()
