"""Experiment 1: end-to-end internal-state recovery and output prediction.

A Dual_EC_DRBG instance is built with a trapdoored Q = d.P (d chosen here, in a
sandbox). From two consecutive observed output blocks the trapdoor holder
recovers the internal state and then predicts all subsequent output.
"""
import time
import csv
import os
from common import DATA, SHOT, screenshot
from src.p256 import CURVE, G
from src.dualec import DualEC
from src.attack import recover_state

TRUNC = 16
TRAPDOOR_D = 0x2f1e9c7a3b5d8406f91c2e7a5b4d10
SEED = 0xC0FFEE1234567890ABCDEF


def main():
    Q = TRAPDOOR_D * G
    rng = DualEC(CURVE, G, Q, seed=SEED, trunc=TRUNC)
    blocks = [rng.next_block() for _ in range(12)]

    t0 = time.time()
    res = recover_state(CURVE, TRAPDOOR_D, Q, blocks[0], blocks[1], TRUNC)
    dt = time.time() - t0

    # Predict every block after the second using the recovered state.
    pred = DualEC(CURVE, G, Q, seed=0, trunc=TRUNC)
    pred.s = res.recovered_state
    predicted = [pred.next_block() for _ in range(len(blocks) - 2)]
    match = sum(p == b for p, b in zip(predicted, blocks[2:]))

    lines = [
        f"curve            = NIST P-256",
        f"truncated bits   = {TRUNC}  (output = {256 - TRUNC} bits/block)",
        f"trapdoor known   = yes  (Q = d.P)",
        f"observed blocks  = 2",
        f"candidates tried = {res.candidates_tried}",
        f"  on curve       = {res.candidates_on_curve}",
        f"state recovered  = {'YES' if res.success else 'NO'}",
        f"recovery time    = {dt:.2f} s",
        f"future blocks predicted correctly = {match}/{len(predicted)}",
    ]
    print("\n".join(lines))

    with open(os.path.join(DATA, "exp1_recovery.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["trunc", "candidates_tried", "candidates_on_curve",
                    "time_s", "predicted_ok", "predicted_total"])
        w.writerow([TRUNC, res.candidates_tried, res.candidates_on_curve,
                    f"{dt:.3f}", match, len(predicted)])
    screenshot(lines, os.path.join(SHOT, "exp1_recovery.png"),
               title="$ python experiments/exp1_recovery.py")
    assert res.success and match == len(predicted)


if __name__ == "__main__":
    main()
