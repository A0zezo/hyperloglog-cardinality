import math

import pytest

from hll import HyperLogLog


def test_small_cardinality_is_close():
    sketch = HyperLogLog(precision=12)
    for i in range(100):
        sketch.add(f"user{i}")
    assert abs(sketch.count() - 100) <= 8


def test_empty_sketch_is_zero():
    assert HyperLogLog().count() == 0
    assert HyperLogLog().estimate == 0


def test_duplicates_do_not_increase_the_estimate():
    sketch = HyperLogLog(precision=10)
    for _ in range(1000):
        sketch.add("same")
    assert sketch.count() == 1


def test_large_cardinality_error_is_within_a_few_percent():
    sketch = HyperLogLog(precision=12)
    n = 100000
    for i in range(n):
        sketch.add(f"key{i}")
    error = abs(sketch.estimate - n) / n
    assert error < 0.05


def test_more_precision_means_less_error():
    # one run is noisy: average the absolute error over five key sets
    errors = {}
    for precision in (8, 12):
        per_run = []
        for trial in range(5):
            sketch = HyperLogLog(precision=precision)
            for i in range(20000):
                sketch.add(f"t{trial}k{i}")
            per_run.append(abs(sketch.estimate - 20000) / 20000)
        errors[precision] = sum(per_run) / len(per_run)
    assert errors[12] < errors[8], errors


def test_standard_error_matches_the_formula():
    sketch = HyperLogLog(precision=10)
    assert sketch.standard_error == pytest.approx(1.04 / math.sqrt(1024))


def test_merge_is_a_union():
    a = HyperLogLog(precision=12)
    b = HyperLogLog(precision=12)
    for i in range(2000):
        a.add(f"a{i}")
    for i in range(2000):
        b.add(f"b{i}")
    merged = HyperLogLog(precision=12).merge(a).merge(b)
    assert abs(merged.estimate - 4000) / 4000 < 0.06


def test_merge_rejects_mismatched_precision():
    with pytest.raises(ValueError):
        HyperLogLog(precision=8).merge(HyperLogLog(precision=10))


def test_memory_is_one_byte_per_register():
    sketch = HyperLogLog(precision=14)
    assert sketch.memory_bytes() == 16384


def test_validation():
    with pytest.raises(ValueError):
        HyperLogLog(precision=3)
    with pytest.raises(ValueError):
        HyperLogLog(precision=21)
    with pytest.raises(TypeError):
        HyperLogLog().add(5)
