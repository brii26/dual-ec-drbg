"""Minimal short-Weierstrass elliptic-curve arithmetic over a prime field.

Pure-Python affine coordinates. Correctness-oriented; used both for NIST P-256
and for small toy curves in the ECDLP-cost experiment.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Tuple


def inv_mod(a: int, m: int) -> int:
    return pow(a % m, -1, m)


def sqrt_mod(a: int, p: int) -> Optional[int]:
    """Square root modulo an odd prime p. Returns a root or None."""
    a %= p
    if a == 0:
        return 0
    if pow(a, (p - 1) // 2, p) != 1:
        return None
    if p % 4 == 3:
        return pow(a, (p + 1) // 4, p)
    # Tonelli-Shanks for p % 4 == 1
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(a, q, p), pow(a, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = (t2 * t2) % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c = i, (b * b) % p
        t, r = (t * c) % p, (r * b) % p
    return r


@dataclass(frozen=True)
class Curve:
    p: int
    a: int
    b: int
    n: int  # order of the base point / subgroup

    def is_on(self, pt: "Point") -> bool:
        if pt.inf:
            return True
        return (pt.y * pt.y - (pt.x ** 3 + self.a * pt.x + self.b)) % self.p == 0

    def lift_x(self, x: int, odd: Optional[int] = None) -> Optional["Point"]:
        """Recover a point from its x-coordinate. `odd` selects the y parity."""
        rhs = (x * x % self.p * x + self.a * x + self.b) % self.p
        y = sqrt_mod(rhs, self.p)
        if y is None:
            return None
        if odd is not None and (y & 1) != (odd & 1):
            y = self.p - y
        return Point(self, x % self.p, y)


class Point:
    __slots__ = ("curve", "x", "y", "inf")

    def __init__(self, curve: Curve, x: Optional[int], y: Optional[int], inf: bool = False):
        self.curve = curve
        self.inf = inf
        self.x = x
        self.y = y

    @classmethod
    def identity(cls, curve: Curve) -> "Point":
        return cls(curve, None, None, inf=True)

    def __eq__(self, o) -> bool:
        if not isinstance(o, Point):
            return NotImplemented
        if self.inf or o.inf:
            return self.inf and o.inf
        return self.x == o.x and self.y == o.y

    def __add__(self, o: "Point") -> "Point":
        if self.inf:
            return o
        if o.inf:
            return self
        p = self.curve.p
        if self.x == o.x and (self.y + o.y) % p == 0:
            return Point.identity(self.curve)
        if self.x == o.x and self.y == o.y:
            m = (3 * self.x * self.x + self.curve.a) * inv_mod(2 * self.y, p) % p
        else:
            m = (o.y - self.y) * inv_mod(o.x - self.x, p) % p
        xr = (m * m - self.x - o.x) % p
        yr = (m * (self.x - xr) - self.y) % p
        return Point(self.curve, xr, yr)

    def __rmul__(self, k: int) -> "Point":
        return self.__mul__(k)

    def __mul__(self, k: int) -> "Point":
        n = self.curve.n
        if n:
            k %= n
        if k == 0 or self.inf:
            return Point.identity(self.curve)
        return _jac_mul(self, k)


def _jac_mul(P: "Point", k: int) -> "Point":
    """Left-to-right double-and-add in Jacobian coordinates (one inversion)."""
    c = P.curve
    p, a = c.p, c.a
    X1, Y1, Z1 = 0, 1, 0  # identity
    bx, by = P.x, P.y     # affine base, Z=1
    for bit in bin(k)[2:]:
        # double (X1:Y1:Z1)
        if Z1 == 0:
            pass
        else:
            YY = Y1 * Y1 % p
            S = 4 * X1 * YY % p
            Z2 = Z1 * Z1 % p
            M = (3 * X1 * X1 + a * Z2 * Z2) % p
            X3 = (M * M - 2 * S) % p
            Y3 = (M * (S - X3) - 8 * YY * YY) % p
            Z3 = 2 * Y1 * Z1 % p
            X1, Y1, Z1 = X3, Y3, Z3
        if bit == "1":
            # mixed add with affine (bx,by,1)
            if Z1 == 0:
                X1, Y1, Z1 = bx, by, 1
            else:
                Z1Z1 = Z1 * Z1 % p
                U2 = bx * Z1Z1 % p
                S2 = by * Z1Z1 % p * Z1 % p
                H = (U2 - X1) % p
                r = (S2 - Y1) % p
                if H == 0:
                    if r == 0:
                        # equal -> double next round via restart
                        YY = Y1 * Y1 % p
                        S = 4 * X1 * YY % p
                        Z2 = Z1 * Z1 % p
                        M = (3 * X1 * X1 + a * Z2 * Z2) % p
                        X1 = (M * M - 2 * S) % p
                        Y1 = (M * (S - X1) - 8 * YY * YY) % p
                        Z1 = 2 * Y1 * Z1 % p
                    else:
                        X1, Y1, Z1 = 0, 1, 0
                else:
                    HH = H * H % p
                    HHH = HH * H % p
                    V = X1 * HH % p
                    X3 = (r * r - HHH - 2 * V) % p
                    Y3 = (r * (V - X3) - Y1 * HHH) % p
                    Z3 = Z1 * H % p
                    X1, Y1, Z1 = X3, Y3, Z3
    if Z1 == 0:
        return Point.identity(c)
    zi = inv_mod(Z1, p)
    zi2 = zi * zi % p
    return Point(c, X1 * zi2 % p, Y1 * zi2 % p * zi % p)
