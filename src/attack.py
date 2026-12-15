"""Trapdoor state-recovery against a Dual_EC_DRBG whose Q = d.P is known.

Given observed output blocks, enumerate the discarded high bits, lift each
candidate x-coordinate to a curve point, map it back through the trapdoor d^-1
to the state point, and confirm the recovered state against the next block.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from .ec import Curve, Point, inv_mod


@dataclass
class RecoveryResult:
    success: bool
    recovered_state: Optional[int]
    candidates_tried: int
    candidates_on_curve: int


def recover_state(curve: Curve, Q_discrete_log_d: int, Q: Point,
                  block_i: int, block_next: int, trunc: int) -> RecoveryResult:
    """Recover the internal state that produced `block_next`.

    `block_i` and `block_next` are consecutive output blocks (low outlen bits).
    `Q_discrete_log_d` is the trapdoor d with Q = d.P.
    """
    outlen = 256 - trunc
    d_inv = inv_mod(Q_discrete_log_d, curve.n)
    mask = (1 << outlen) - 1
    tried = on_curve = 0
    for high in range(1 << trunc):
        tried += 1
        rx = (high << outlen) | block_i
        if rx >= curve.p:
            continue
        R = curve.lift_x(rx)
        if R is None:
            continue
        on_curve += 1
        A = d_inv * R                     # A = s.P  (state point)
        s_next = A.x % curve.p            # candidate next state
        Rn = s_next * Q
        if (Rn.x % curve.p) & mask == block_next:
            return RecoveryResult(True, s_next, tried, on_curve)
    return RecoveryResult(False, None, tried, on_curve)
