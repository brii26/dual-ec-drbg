"""Verifiable 'nothing-up-my-sleeve' derivation of Q by hash-to-curve (mitigation)."""
from __future__ import annotations
import hashlib
from .ec import Curve, Point


def derive_q(curve: Curve, seed: bytes) -> tuple[Point, int]:
    """Return (Q, counter) where Q is the first hashed candidate on the curve."""
    counter = 0
    while True:
        h = hashlib.sha256(seed + counter.to_bytes(4, "big")).digest()
        x = int.from_bytes(h, "big") % curve.p
        pt = curve.lift_x(x, odd=0)
        if pt is not None and not pt.inf:
            return pt, counter
        counter += 1


def transcript(curve: Curve, seed: bytes) -> str:
    q, c = derive_q(curve, seed)
    return (f"seed={seed!r} counter={c}\n"
            f"Qx={hex(q.x)}\nQy={hex(q.y)}\non_curve={curve.is_on(q)}")
