"""Experiment 5: generation throughput of Dual_EC_DRBG versus the SP 800-90A
alternatives HMAC-DRBG and CTR-DRBG. Dual_EC is both slow and trapdoorable;
this quantifies the performance half of that argument.
"""
import time
import csv
import os
from common import DATA
from src.p256 import CURVE, G
from src.dualec import DualEC
from src.safe_drbg import HmacDRBG, CtrDRBG
from src.verifiable_q import derive_q

NBYTES = 4096


def bench(make, nbytes, reps=3):
    best = float("inf")
    for _ in range(reps):
        gen = make()
        t0 = time.time()
        gen.generate(nbytes)
        best = min(best, time.time() - t0)
    return nbytes / best / 1024.0  # KB/s


def main():
    Q, _ = derive_q(CURVE, b"benchmark seed")
    rows = [
        ["Dual_EC_DRBG (P-256)", bench(lambda: DualEC(CURVE, G, Q, 12345, 16), NBYTES)],
        ["HMAC-DRBG (SHA-256)", bench(lambda: HmacDRBG(b"seed-material-32-bytes-long!!"), NBYTES)],
        ["CTR-DRBG (AES-256)", bench(lambda: CtrDRBG(b"seed-material-32-bytes-long!!"), NBYTES)],
    ]
    for name, kbs in rows:
        print(f"{name:28s} {kbs:12.1f} KB/s")
    ref = rows[0][1]
    with open(os.path.join(DATA, "exp5_benchmark.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["drbg", "throughput_kib_s", "speedup_vs_dualec"])
        for name, kbs in rows:
            w.writerow([name, f"{kbs:.1f}", f"{kbs/ref:.1f}"])


if __name__ == "__main__":
    main()
