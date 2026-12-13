"""How wrong is the estimate, and what does it cost in memory?"""
import time

from hll import HyperLogLog

print("relative error against exact cardinality (one sketch per row)")
print(f"{'n':>9}{'p=8':>9}{'p=10':>9}{'p=12':>9}{'p=14':>9}")
for n in (100, 1000, 10000, 100000, 500000):
    errors = []
    for precision in (8, 10, 12, 14):
        sketch = HyperLogLog(precision=precision)
        for i in range(n):
            sketch.add(f"item{i}")
        errors.append(abs(sketch.estimate - n) / n)
    print(f"{n:>9}" + "".join(f"{e * 100:>8.2f}%" for e in errors))

print()
print(f"{'precision':>10}{'registers':>11}{'memory':>9}{'theoretical SE':>16}")
for precision in (8, 10, 12, 14):
    sketch = HyperLogLog(precision=precision)
    print(f"{precision:>10}{sketch.m:>11}{sketch.memory_bytes():>8} B"
          f"{sketch.standard_error * 100:>15.2f}%")

print()
print("merging two sketches is a union, not a sum")
a = HyperLogLog(precision=12)
b = HyperLogLog(precision=12)
for i in range(50000):
    a.add(f"a{i}")
for i in range(50000):
    b.add(f"b{i}")
merged = HyperLogLog(precision=12).merge(a).merge(b)
print(f"  a={a.count()} b={b.count()} merged={merged.count()} "
      f"(true union 100000, sum would be {a.count() + b.count()})")

print()
sketch = HyperLogLog(precision=12)
t0 = time.perf_counter()
for i in range(200000):
    sketch.add(f"k{i}")
elapsed = time.perf_counter() - t0
print(f"throughput: {200000 / elapsed / 1000:.0f}k adds per second, "
      f"{sketch.memory_bytes()} bytes held for 200,000 keys")
