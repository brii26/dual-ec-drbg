import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
DATA = os.path.join(ROOT, "results", "data")
FIG = os.path.join(ROOT, "results", "figures")
SHOT = os.path.join(ROOT, "results", "screenshots")
for _d in (DATA, FIG, SHOT):
    os.makedirs(_d, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "figure.dpi": 150,
})


def screenshot(lines, path, title="$ python experiment.py"):
    """Render a console transcript as a terminal-style PNG."""
    text = "\n".join(lines)
    h = max(1.4, 0.23 * (len(lines) + 3))
    fig = plt.figure(figsize=(7.6, h))
    fig.patch.set_facecolor("#0d1117")
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.set_facecolor("#0d1117")
    ax.text(0.02, 0.97, title, color="#7ee787", family="monospace",
            fontsize=10, va="top", ha="left", weight="bold")
    ax.text(0.02, 0.90, text, color="#c9d1d9", family="monospace",
            fontsize=9.5, va="top", ha="left")
    fig.savefig(path, facecolor="#0d1117", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print("[saved]", path)
