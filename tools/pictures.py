"""Charts of the README in windows: python tools/pictures.py. Two of the figures come from `gvmreport charts`."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/style")]

from replay import replay  # noqa: E402
from wykres import okno, plt  # noqa: E402

from gvmreport.charts import COLORS, evidence_figure, plan_figure  # noqa: E402
from gvmreport.model import DEFAULT_QOD, select, unique  # noqa: E402
from gvmreport.plan import plan  # noqa: E402

ASSETS = ROOT / "docs/assets"


def hour():
    """Results of each class over the hour of the scan and the progress that the log shows."""
    r = replay()
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    for level in ("High", "Medium", "Low", "Log"):
        times = [t / 60 for t, f in r.results if f.level == level]
        ax.step(
            [0, *times, r.seconds / 60], [0, *range(1, len(times) + 1), len(times)], where="post", color=COLORS[level]
        )
        ax.text(
            r.seconds / 60 + 0.7,
            len(times),
            f"{level} {len(times)}",
            va="center",
            color=COLORS[level],
            fontweight="bold",
        )
    ax.set_xlim(0, 71)
    ax.set_ylim(0, 230)
    ax.set_xlabel("minutes since the start, 22:21 on 4 December 2026")
    ax.set_ylabel("results in the file")
    right = ax.twinx()
    done = [(t / 60, p) for t, p in r.progress if t <= r.seconds]
    right.step(*zip(*done, strict=True), where="post", color="black", linestyle=":", linewidth=1.4)
    right.set_ylim(0, 105)
    right.set_ylabel("progress in the log, percent (dotted)")
    right.grid(visible=False)
    right.spines["right"].set_visible(True)
    return fig


def main() -> None:
    scan = replay().scan
    once = unique(select(scan.findings))
    sure = select(once, DEFAULT_QOD)
    items = plan(once)
    todo = {
        "hour": (
            hour(),
            "The hour of the scan, from the report and the log",
            "clock",
            ["59 minutes 43 seconds", "97 Critical have no time: they are not in the file"],
        ),
        "evidence": (
            evidence_figure(once),
            "How sure the scanner is",
            "question",
            [
                f"{len(once)} different findings",
                f"{len(sure)} at {DEFAULT_QOD} % and more",
            ],
        ),
        "plan": (
            plan_figure(items),
            "gvmreport plan",
            "notepad",
            [f"{len(items)} repairs for what is in the file", "the 97 Critical results are not in it"],
        ),
    }
    for name, (fig, title, icon, status) in todo.items():
        print(name, okno(fig, ASSETS / f"{name}.png", title, icon, status=status))


if __name__ == "__main__":
    main()
