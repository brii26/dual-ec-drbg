"""Experiment 2: attacker work as a function of the number of truncated bits.

For each truncation width we recover the state from several independent seeds
and record the number of candidate high-bit values tested and the wall-clock
time. The expected work is 2^(trunc-1) candidates; we confirm it empirically.
"""
import time
import csv
import os
import statistics
from common import DATA
from src.p256 import CURVE, G
from src.dualec import DualEC
from src.attack import recover_state

TRAPDOOR_D = 0x2f1e9c7a3b5d8406f91c2e7a5b4d10
TRUNCS = [8, 10, 12, 14, 16]
SEEDS = [0x1111 + 0x9E3779B97F4A7C15 * i for i in range(5)]


def main():
    Q = TRAPDOOR_D * G
    rows = []
    for trunc in TRUNCS:
        tried, times = [], []
        for seed in SEEDS:
            rng = DualEC(CURVE, G, Q, seed=seed, trunc=trunc)
            b1, b2 = rng.next_block(), rng.next_block()
            t0 = time.time()
            res = recover_state(CURVE, TRAPDOOR_D, Q, b1, b2, trunc)
            times.append(time.time() - t0)
            assert res.success
            tried.append(res.candidates_tried)
        row = [trunc, 1 << (trunc - 1),
               round(statistics.mean(tried), 1),
               round(statistics.mean(times), 4)]
        rows.append(row)
        print(f"trunc={trunc:2d}  expected~{1<<(trunc-1):>6}  "
              f"mean_tried={row[2]:>8}  mean_time={row[3]:.4f}s")

    with open(os.path.join(DATA, "exp2_truncation.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["trunc", "expected_avg_candidates",
                    "mean_candidates", "mean_time_s"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
