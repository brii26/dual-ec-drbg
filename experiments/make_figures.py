"""Build publication figures from the experiment CSV outputs."""
import csv
import os
import math
from common import DATA, FIG
import matplotlib.pyplot as plt

AC = "#1f4e79"   # accent
AC2 = "#b23a2e"  # contrast


def read(name):
    with open(os.path.join(DATA, name)) as f:
        return list(csv.DictReader(f))


def fig_truncation():
    rows = read("exp2_truncation.csv")
    t = [int(r["trunc"]) for r in rows]
    meas = [float(r["mean_candidates"]) for r in rows]
    exp = [float(r["expected_avg_candidates"]) for r in rows]
    fig, ax = plt.subplots(figsize=(3.4, 2.5))
    ax.plot(t, exp, "--", color="grey", label=r"$2^{\,b-1}$ (expected)")
    ax.plot(t, meas, "o-", color=AC, label="measured")
    ax.set_yscale("log", base=2)
    ax.set_xlabel("truncated high bits $b$")
    ax.set_ylabel("candidate high-bit values")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_truncation.pdf"))
    fig.savefig(os.path.join(FIG, "fig_truncation.png"))
    print("[fig] truncation")


def fig_candidates():
    rows = read("exp3_candidates.csv")
    b = [int(r["revealed_bits_of_next_block"]) for r in rows]
    s = [int(r["surviving_candidates"]) for r in rows]
    fig, ax = plt.subplots(figsize=(3.4, 2.5))
    ax.plot(b, s, "s-", color=AC2)
    ax.set_yscale("log")
    ax.set_xlabel("revealed bits of the next block")
    ax.set_ylabel("surviving candidate states")
    ax.axhline(1, color="grey", lw=0.8, ls=":")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_candidates.pdf"))
    fig.savefig(os.path.join(FIG, "fig_candidates.png"))
    print("[fig] candidates")


def fig_ecdlp():
    rows = read("exp4_ecdlp.csv")
    n = [float(r["group_order"]) for r in rows]
    steps = [float(r["bsgs_steps"]) for r in rows]
    ext = read("exp4_extrapolation.csv")[0]
    c = float(ext["fitted_c"])
    fig, ax = plt.subplots(figsize=(3.4, 2.5))
    ax.plot(n, steps, "o", color=AC, label="BSGS steps")
    xs = [min(n), max(n)]
    ax.plot(xs, [c * math.sqrt(x) for x in xs], "--", color="grey",
            label=r"$c\sqrt{n}$ fit")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("group order $n$")
    ax.set_ylabel("BSGS steps")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_ecdlp.pdf"))
    fig.savefig(os.path.join(FIG, "fig_ecdlp.png"))
    print("[fig] ecdlp")


def fig_throughput():
    rows = read("exp5_benchmark.csv")
    names = [r["drbg"].split(" (")[0] for r in rows]
    vals = [float(r["throughput_kib_s"]) for r in rows]
    fig, ax = plt.subplots(figsize=(3.4, 2.5))
    colors = [AC2, AC, AC]
    y = range(len(names))
    ax.barh(list(y), vals, color=colors)
    ax.set_xscale("log")
    ax.set_yticks(list(y)); ax.set_yticklabels(names, fontsize=7)
    ax.set_xlabel("throughput (KiB/s, log)")
    for i, v in enumerate(vals):
        ax.text(v, i, f" {v:,.0f}", va="center", fontsize=6.5)
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_throughput.pdf"))
    fig.savefig(os.path.join(FIG, "fig_throughput.png"))
    print("[fig] throughput")


if __name__ == "__main__":
    fig_truncation()
    fig_candidates()
    fig_ecdlp()
    fig_throughput()
