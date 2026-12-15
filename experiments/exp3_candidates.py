"""Experiment 3: how much output the attacker needs to pin down the state.

Using only the first block, every high-bit guess that lifts to a curve point
yields a distinct candidate state. Revealing successive bits of the next block
filters these candidates. We count survivors as a function of revealed bits,
showing a single block plus a few bits uniquely determines the state.
"""
import csv
import os
from common import DATA
from src.p256 import CURVE, G
from src.dualec import DualEC
from src.ec import inv_mod

TRAPDOOR_D = 0x2f1e9c7a3b5d8406f91c2e7a5b4d10
TRUNC = 14
SEED = 0xBADC0DE12345


def main():
    Q = TRAPDOOR_D * G
    outlen = 256 - TRUNC
    rng = DualEC(CURVE, G, Q, seed=SEED, trunc=TRUNC)
    b1, b2 = rng.next_block(), rng.next_block()
    d_inv = inv_mod(TRAPDOOR_D, CURVE.n)

    # All candidate states consistent with the first block alone.
    cand = []
    for high in range(1 << TRUNC):
        rx = (high << outlen) | b1
        if rx >= CURVE.p:
            continue
        R = CURVE.lift_x(rx)
        if R is None:
            continue
        s_next = (d_inv * R).x % CURVE.p
        pred_full = ((s_next * Q).x % CURVE.p)
        cand.append(pred_full)

    rows = []
    for bits in range(0, outlen + 1, 8):
        mask = ((1 << bits) - 1)
        target = b2 & mask
        survivors = sum(1 for c in cand if (c & mask) == target)
        rows.append([bits, survivors])
        if survivors <= 1 and bits > 0:
            print(f"revealed_bits={bits:3d}  survivors={survivors}")
            break
        print(f"revealed_bits={bits:3d}  survivors={survivors}")

    print(f"candidate states from first block alone: {len(cand)}")
    with open(os.path.join(DATA, "exp3_candidates.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["revealed_bits_of_next_block", "surviving_candidates"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
