"""Three charts of a report. matplotlib is needed only here: pip install 'gvmreport[charts]'."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from gvmreport.model import DEFAULT_QOD, LEVELS, Finding, Scan, count_levels, qod_meaning, select, unique
from gvmreport.plan import Item, plan

if TYPE_CHECKING:
    from matplotlib.figure import Figure

COLORS = {"Critical": "#7a0f1c", "High": "#d02020", "Medium": "#f2a51f", "Low": "#3f7fd0", "Log": "#a8a8a8"}


def funnel(scan: Scan) -> list[tuple[str, dict[str, int]]]:
    """From everything the scan counted to the list worth reading, step by step."""
    weak = select(scan.findings)
    rows = [("Counted by the scan", dict(scan.total))] if scan.total else []
    return [
        *rows,
        ("In the exported file, without Log", count_levels(weak)),
        ("Every weakness once", count_levels(unique(weak))),
        (f"Quality of detection {DEFAULT_QOD} and more", count_levels(unique(select(weak, DEFAULT_QOD)))),
    ]


def funnel_figure(scan: Scan) -> Figure:
    import matplotlib.pyplot as plt

    rows = funnel(scan)
    fig, ax = plt.subplots(figsize=(8.2, 3.5))
    for y, (_, counts) in enumerate(rows):
        x = 0
        for level in LEVELS:
            n = counts.get(level, 0)
            ax.barh(y, n, left=x, color=COLORS[level], height=0.62, label=level if y == 0 else None)
            if n >= 20:
                ax.text(
                    x + n / 2,
                    y,
                    str(n),
                    ha="center",
                    va="center",
                    color="black" if level in ("Medium", "Log") else "white",
                )
            x += n
        ax.text(x + 6, y, str(x), va="center", fontweight="bold")
    ax.set_yticks(range(len(rows)), [name for name, _ in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, max(1, *(sum(c.values()) for _, c in rows)) * 1.1)
    ax.set_xlabel("results")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", ncols=1)
    return fig


def evidence_figure(findings: Sequence[Finding]) -> Figure:
    """How the scanner knows what it reports: findings by quality of detection."""
    import matplotlib.pyplot as plt

    groups: dict[int, list[Finding]] = {}
    for f in findings:
        groups.setdefault(f.qod, []).append(f)
    qods = sorted(groups, reverse=True)
    fig, ax = plt.subplots(figsize=(8.2, 1.4 + 0.36 * len(qods)))
    for y, qod in enumerate(qods):
        x, counts = 0, count_levels(groups[qod])
        for level in LEVELS:
            ax.barh(y, counts[level], left=x, color=COLORS[level], height=0.66)
            x += counts[level]
        ax.text(x + 3, y, f"{x}, worst {max(f.severity for f in groups[qod]):.1f}", va="center")
    ax.set_yticks(range(len(qods)), [f"{qod_meaning(q)}  {q} %" for q in qods])
    border = sum(q >= DEFAULT_QOD for q in qods) - 0.5
    ax.axhline(border, color="black", linestyle=":", linewidth=1.2)
    ax.text(ax.get_xlim()[1], border - 0.1, "above the line: shown by default", ha="right", va="bottom")
    ax.set_xlim(0, max(map(len, groups.values()), default=1) * 1.3)
    ax.invert_yaxis()
    ax.set_xlabel("different findings")
    ax.grid(axis="y", visible=False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[level]) for level in LEVELS if count_levels(findings)[level]]
    ax.legend(handles, [level for level in LEVELS if count_levels(findings)[level]], loc="upper right")
    return fig


def plan_figure(items: Sequence[Item]) -> Figure:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    names = [i.repair.title for i in items]
    sure = [i.sure for i in items]
    rest = [len(i.findings) - i.sure for i in items]
    ax.barh(names, sure, color="#000080", label=f"quality of detection {DEFAULT_QOD} and more")
    ax.barh(names, rest, left=sure, color="#9db4d8", label="below, mostly version banners")
    for y, item in enumerate(items):
        ax.text(len(item.findings) + 1.5, y, f"{item.sure} of {len(item.findings)}", va="center")
    ax.set_xlim(0, max(map(len, (i.findings for i in items)), default=1) * 1.14)
    ax.invert_yaxis()
    ax.set_xlabel("findings closed, every weakness once")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right")
    return fig


def figures(scan: Scan) -> dict[str, Figure]:
    once = unique(select(scan.findings))
    return {"funnel": funnel_figure(scan), "evidence": evidence_figure(once), "plan": plan_figure(plan(once))}


def save(scan: Scan, folder: str | Path) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, fig in figures(scan).items():
        paths.append(folder / f"{name}.png")
        fig.savefig(paths[-1], dpi=160, bbox_inches="tight")
    return paths
