"""Experiment 4: the mitigation.

(a) Derive Q by verifiable hash-to-curve so that no scalar d with Q = d.P is
    known to anyone; the attack of exp1 then has no trapdoor to use.
(b) Quantify the only remaining route -- solving the ECDLP for d -- on small
    prime-order curves with baby-step giant-step, fit the sqrt(n) scaling, and
    extrapolate to the 256-bit group.
"""
import csv
import os
import math
import time
import random
from common import DATA, SHOT, screenshot
from src.p256 import CURVE, G, N
from src.verifiable_q import derive_q
from src.attack import recover_state
from src.dualec import DualEC
from src.toy_ecdlp import toy_curves, bsgs

SEED = b"IF4020-Kriptografi-2026/2027 verifiable Q v1"


def part_a():
    Q, counter = derive_q(CURVE, SEED)
    lines = [
        "verifiable Q derivation (nothing-up-my-sleeve)",
        f"seed     = {SEED.decode()}",
        f"counter  = {counter}",
        f"Qx       = {hex(Q.x)}",
        f"Qy       = {hex(Q.y)}",
        f"on_curve = {CURVE.is_on(Q)}",
        "",
        "attacker has no d with Q = d.P -> trapdoor recovery is not applicable",
    ]
    # Demonstrate the attack cannot run without the trapdoor: a wrong guess for d
    # fails to recover the state.
    rng = DualEC(CURVE, G, Q, seed=0xABCDEF, trunc=16)
    b1, b2 = rng.next_block(), rng.next_block()
    wrong_d = random.randrange(2, N)
    res = recover_state(CURVE, wrong_d, Q, b1, b2, 16)
    lines.append(f"recovery with a guessed d: success = {res.success}")
    print("\n".join(lines))
    screenshot(lines, os.path.join(SHOT, "exp4_verifiable_q.png"),
               title="$ python experiments/exp4_mitigation.py  # part (a)")
    return not res.success


def part_b():
    sizes = [1009, 5003, 20011, 80021, 300007]
    curves = toy_curves(sizes)
    rows = []
    print("\nECDLP cost (baby-step giant-step) on prime-order curves:")
    for cur, g, order in curves:
        d = random.randrange(2, order)
        Q = d * g
        t0 = time.time()
        rec, steps = bsgs(g, Q, order)
        dt = time.time() - t0
        assert rec == d
        rows.append([order, steps, round(dt, 4)])
        print(f"  order={order:>8}  sqrt(order)={math.isqrt(order):>5}  "
              f"steps={steps:>6}  time={dt:.4f}s")

    # Fit steps = c * sqrt(order); extrapolate to the P-256 subgroup order.
    cs = [r[1] / math.sqrt(r[0]) for r in rows]
    c = sum(cs) / len(cs)
    extrapolated = c * math.sqrt(N)
    print(f"\n  fitted constant c  = {c:.3f}")
    print(f"  extrapolated steps for P-256 ~ {extrapolated:.3e} "
          f"(~2^{math.log2(extrapolated):.1f})")

    with open(os.path.join(DATA, "exp4_ecdlp.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group_order", "bsgs_steps", "time_s"])
        w.writerows(rows)
    with open(os.path.join(DATA, "exp4_extrapolation.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fitted_c", "p256_order", "extrapolated_steps", "log2_steps"])
        w.writerow([f"{c:.4f}", N, f"{extrapolated:.6e}",
                    f"{math.log2(extrapolated):.3f}"])


def main():
    ok = part_a()
    part_b()
    assert ok


if __name__ == "__main__":
    main()
