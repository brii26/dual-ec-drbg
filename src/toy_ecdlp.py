"""Small-curve ECDLP cost measurement.

Without the trapdoor, recovering d from (P, Q = d.P) is exactly the elliptic
curve discrete logarithm problem. We solve it on small curves with baby-step
giant-step to measure how the work scales (~ sqrt(n)) and extrapolate to the
256-bit setting, showing the mitigation reduces to an infeasible problem.
"""
from __future__ import annotations
import math
from .ec import Curve, Point

_SMALL = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]


def isprime(n: int) -> bool:
    if n < 2:
        return False
    for q in _SMALL:
        if n % q == 0:
            return n == q
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in _SMALL:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def nextprime(n: int) -> int:
    n += 1
    while not isprime(n):
        n += 1
    return n


def _legendre(a: int, p: int) -> int:
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def curve_order(p: int, a: int, b: int) -> int:
    s = sum(_legendre(x * x % p * x + a * x + b, p) for x in range(p))
    return p + 1 + s


def find_prime_order_curve(p: int):
    """Return (Curve, G, order) with a prime group order, or None."""
    for a in range(1, 8):
        for b in range(1, 8):
            if (4 * a ** 3 + 27 * b ** 2) % p == 0:
                continue
            order = curve_order(p, a, b)
            if isprime(order):
                cur = Curve(p=p, a=a, b=b, n=order)
                for x in range(1, p):
                    g = cur.lift_x(x, odd=0)
                    if g is not None and not g.inf:
                        return cur, g, order
    return None


def toy_curves(target_sizes):
    out = []
    for approx in target_sizes:
        p = nextprime(approx)
        for _ in range(60):
            res = find_prime_order_curve(p)
            if res:
                out.append(res)
                break
            p = nextprime(p)
    return out


def bsgs(P: Point, Q: Point, order: int) -> tuple[int, int]:
    """Return (d, steps) with d.P = Q using baby-step giant-step."""
    m = int(math.isqrt(order)) + 1
    table = {}
    cur = Point.identity(P.curve)
    for j in range(m):
        key = (cur.x, cur.y) if not cur.inf else (None, None)
        table.setdefault(key, j)
        cur = cur + P
    giant = ((order - m) % order) * P        # -m.P
    gamma = Q
    steps = m
    for i in range(m + 1):
        key = (gamma.x, gamma.y) if not gamma.inf else (None, None)
        steps += 1
        if key in table:
            return (i * m + table[key]) % order, steps
        gamma = gamma + giant
    raise ValueError("no solution")
