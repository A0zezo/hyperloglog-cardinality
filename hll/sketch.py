"""HyperLogLog: distinct counts in kilobytes instead of a set of every key.

Each key is hashed; the sketch keeps, per register, the length of the run of leading
zeros in its hash. The estimate is the harmonic mean of those registers scaled by a
constant, with a small-range correction for low cardinalities.

The standard error is about 1.04 / sqrt(m) where m = 2**precision registers.
"""
from __future__ import annotations

import hashlib
import math


class HyperLogLog:
    def __init__(self, precision: int = 12):
        if not 4 <= precision <= 20:
            raise ValueError("precision must be between 4 and 20")
        self.precision = precision
        self.m = 1 << precision
        self.registers = bytearray(self.m)
        self._alpha = self._alpha_for(self.m)

    @staticmethod
    def _alpha_for(m: int) -> float:
        if m == 16:
            return 0.673
        if m == 32:
            return 0.697
        if m == 64:
            return 0.709
        return 0.7213 / (1.0 + 1.079 / m)

    # ---------- hashing ----------
    def _hash(self, key: str) -> int:
        if not isinstance(key, str):
            raise TypeError("keys must be strings")
        return int.from_bytes(hashlib.blake2b(key.encode(), digest_size=8).digest(), "little")

    def _index_and_rank(self, hashed: int):
        index = hashed & (self.m - 1)
        remaining = hashed >> self.precision
        # rank = position of the leftmost 1 bit in the remaining bits, 1-based
        rank = 1
        while remaining and not (remaining & 1):
            rank += 1
            remaining >>= 1
        if remaining == 0:
            rank = 65 - self.precision
        return index, rank

    # ---------- interface ----------
    def add(self, key: str) -> "HyperLogLog":
        index, rank = self._index_and_rank(self._hash(key))
        if rank > self.registers[index]:
            self.registers[index] = rank
        return self

    def update_many(self, keys):
        for key in keys:
            self.add(key)
        return self

    @property
    def estimate(self) -> float:
        total = sum(2.0 ** -r for r in self.registers)
        raw = self._alpha * self.m * self.m / total
        zeros = self.registers.count(0)
        if raw <= 2.5 * self.m and zeros:
            # small-range correction: linear counting
            return self.m * math.log(self.m / zeros)
        return raw

    def count(self) -> int:
        return int(round(self.estimate))

    @property
    def standard_error(self) -> float:
        return 1.04 / math.sqrt(self.m)

    def merge(self, other: "HyperLogLog") -> "HyperLogLog":
        if self.precision != other.precision:
            raise ValueError("can only merge sketches with the same precision")
        for i, value in enumerate(other.registers):
            if value > self.registers[i]:
                self.registers[i] = value
        return self

    def memory_bytes(self) -> int:
        return self.m
