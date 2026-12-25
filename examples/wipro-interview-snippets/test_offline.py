"""Offline checks for the Wipro coding answers. Standard library only.

  uv run --locked test_offline.py
"""

import sys

from coding import (flatten_iterative, flatten_recursive, maximum_builtin, maximum_loop,
                    second_largest_distinct, second_largest_sorted, second_largest_with_duplicates)

PASSED = 0


def check(name, cond, detail=""):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL {name} {detail}")
    PASSED += 1
    print(f"ok  {name}")


def raises(fn, exc, *args):
    try:
        fn(*args)
    except exc:
        return True
    return False


cases = [([3, 5, 1, 5, 2], 3), ([5, 5, 3], 3), ([7], None), ([], None), ([4, 4], None), ([-4, -1, -9], -4), ([1, 2], 1)]
for nums, want in cases:
    check(f"second largest distinct {nums} -> {want}", second_largest_distinct(nums) == want, repr(second_largest_distinct(nums)))
    check(f"second largest via sorting {nums} -> {want}", second_largest_sorted(nums) == want)
check("second largest counting duplicates [5, 5, 3] -> 5", second_largest_with_duplicates([5, 5, 3]) == 5)
check("second largest counting duplicates needs two elements", second_largest_with_duplicates([5]) is None)

nested = [1, [2, [3, [4, 5]], 6], (7, [8]), "ab"]
want = [1, 2, 3, 4, 5, 6, 7, 8, "ab"]
check("flatten recursive keeps order and strings whole", flatten_recursive(nested) == want, repr(flatten_recursive(nested)))
check("flatten iterative matches recursive", flatten_iterative(nested) == want)
check("flatten empty list", flatten_recursive([]) == [] and flatten_iterative([]) == [])
deep = [0]
for _ in range(3000):
    deep = [deep]
check("flatten iterative handles 3000 levels of nesting", flatten_iterative(deep) == [0])
check("flatten recursive hits the recursion limit on 3000 levels", raises(flatten_recursive, RecursionError, deep))

check("maximum loop matches built-in", maximum_loop([3, 9, 2]) == maximum_builtin([3, 9, 2]) == 9)
check("maximum with all negatives", maximum_loop([-8, -3, -5]) == -3)
check("maximum of one element", maximum_loop([42]) == 42)
check("maximum of empty list raises ValueError", raises(maximum_loop, ValueError, []) and raises(maximum_builtin, ValueError, []))

print(f"\n{PASSED} checks passed")
