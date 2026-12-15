"""Dual_EC_DRBG generator (educational, SP 800-90A style).

State update uses P; output is derived from Q with the top `trunc` bits of the
x-coordinate discarded, matching the design analysed by Shumow-Ferguson (2007)
and Checkoway et al. (CCS 2016).
"""
from __future__ import annotations
from .ec import Curve, Point

FIELD_BITS = 256


class DualEC:
    def __init__(self, curve: Curve, P: Point, Q: Point, seed: int, trunc: int = 16):
        self.curve = curve
        self.P = P
        self.Q = Q
        self.s = seed % curve.n
        self.trunc = trunc
        self.outlen = FIELD_BITS - trunc

    def _step(self):
        A = self.s * self.P          # A = s.P ; its x becomes the new state
        self.s = A.x % self.curve.p
        R = self.s * self.Q          # output point
        return R.x % self.curve.p

    def next_block(self) -> int:
        """Return one output block: the low `outlen` bits of x(s.Q)."""
        r = self._step()
        return r & ((1 << self.outlen) - 1)

    def generate(self, nbytes: int) -> bytes:
        need = nbytes * 8
        bits, got = 0, 0
        while got < need:
            bits = (bits << self.outlen) | self.next_block()
            got += self.outlen
        bits >>= (got - need)
        return bits.to_bytes(nbytes, "big")
