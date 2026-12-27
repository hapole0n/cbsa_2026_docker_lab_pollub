"""Rows to text: aligned columns for the console or a table for Markdown."""

from __future__ import annotations

from collections.abc import Sequence


def shorten(text: str, width: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= width else text[: width - 3].rstrip() + "..."


def table(head: Sequence[str], rows: Sequence[Sequence[object]], markdown: bool = False) -> str:
    cells = [[str(c) for c in row] for row in rows]
    numeric = [bool(cells) and all(r[i].replace(".", "", 1).isdigit() for r in cells) for i in range(len(head))]
    if markdown:
        lines = [
            list(head),
            ["---:" if n else "---" for n in numeric],
            *([c.replace("|", "\\|") for c in r] for r in cells),
        ]
        return "\n".join("| " + " | ".join(r) + " |" for r in lines)
    widths = [max(len(r[i]) for r in [list(head), *cells]) for i in range(len(head))]

    def line(row: Sequence[str]) -> str:
        return "  ".join(
            c.rjust(w) if n else c.ljust(w) for c, w, n in zip(row, widths, numeric, strict=True)
        ).rstrip()

    return "\n".join([line(head), "  ".join("-" * w for w in widths), *map(line, cells)])
