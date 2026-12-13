# hyperloglog-cardinality

HyperLogLog distinct counting: one byte per register, a harmonic mean over them, and a
linear-counting correction for small cardinalities. The demo measures the relative error at four
precisions and the memory each one holds.

## Layout

```
hll/sketch.py        HyperLogLog with blake2b hashing, merge, standard error
tests/test_hll.py    10 tests: small counts, duplicates, 100,000-key error, merge as union
demo.py             the runs whose output is below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
relative error against exact cardinality (one sketch per row)
        n      p=8     p=10     p=12     p=14
      100    5.53%    3.60%    0.81%    0.70%
     1000    1.84%    0.10%    1.18%    0.20%
    10000    3.13%    1.38%    2.18%    0.64%
   100000    6.79%    2.62%    1.87%    0.31%
   500000    2.84%    4.42%    0.40%    0.44%

 precision  registers   memory  theoretical SE
         8        256     256 B           6.50%
        10       1024    1024 B           3.25%
        12       4096    4096 B           1.62%
        14      16384   16384 B           0.81%

merging two sketches is a union, not a sum
  a=50265 b=50187 merged=101225 (true union 100000, sum would be 100452)

throughput: 770k adds per second, 4096 bytes held for 200,000 keys
```

`python -m pytest -q`:

```
10 passed in 0.42s
```

## What the numbers say

- Error tracks the theory: at precision 12 (4,096 registers, 4 KiB) the worst relative error across
  100 to 500,000 distinct keys is 2.18 percent against a theoretical standard error of 1.62 percent.
  At precision 8 (256 bytes) errors reach 6.8 percent against 6.5 percent expected.
- Memory is one byte per register and never grows: 4 KiB holds 200,000 keys, and the same sketch
  would hold 200 million.
- Merging is a register-wise maximum, so two sketches of 50,000 keys merge to 101,225 against a true
  union of 100,000. Adding the two counts would give 100,452, which is wrong for overlapping sets.
- Throughput is about 770k adds per second in pure Python, hashing included.

## Limits

- One hash function per key (blake2b). Real implementations use a single 64-bit hash split into
  index and rank bits, which is why they are faster.
- No sparse representation for small cardinalities, no bias correction table for the mid-range, and
  no support for removals or sliding windows.
- The error is probabilistic: a single run can land outside the standard error, which is why the
  table shows individual runs rather than a claim of a guarantee.
