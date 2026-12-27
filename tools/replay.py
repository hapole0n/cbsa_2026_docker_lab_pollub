"""The hour of the scan: every result at the time that the report gives, the progress from the log of that evening."""

from __future__ import annotations

import re
from bisect import bisect_right
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from gvmreport.model import Finding, Scan
from gvmreport.parse import load
from gvmreport.ports import scanner_ports

ROOT = Path(__file__).resolve().parent.parent
#: The log has the clock of Lublin, in December one hour ahead of the UTC in the report.
LOCAL = timezone(timedelta(hours=1))
LINE = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\s+status=(\w+) progress=(-?\d+)%", re.MULTILINE)


@dataclass
class Replay:
    scan: Scan
    start: datetime
    seconds: float
    results: list[tuple[float, Finding]]
    progress: list[tuple[float, int]]

    def clock(self, t: float) -> datetime:
        return (self.start + timedelta(seconds=t)).astimezone(LOCAL)

    def until(self, t: float) -> list[Finding]:
        """Everything that was known t seconds after the start."""
        return [f for _, f in self.results[: bisect_right(self.results, t, key=lambda r: r[0])]]

    def percent(self, t: float) -> int:
        """The last value that the log had seen, it was written about every two minutes."""
        return max((p for when, p in self.progress if when <= t), default=0)

    @property
    def ports(self) -> list[int]:
        return sorted(scanner_ports(self.scan))

    def times(self, n: int, even: float = 0.45) -> list[float]:
        """n moments of the hour. Results come in bursts, so the film follows both the clock and the results."""
        end = self.seconds
        steps, out = 4000, []
        count = [
            sum(when <= end * i / steps for when, _ in self.results) / len(self.results) for i in range(steps + 1)
        ]
        mixed = [even * i / steps + (1 - even) * c for i, c in enumerate(count)]
        for k in range(n):
            out.append(end * min(bisect_right(mixed, k / (n - 1)), steps) / steps)
        return out


def replay() -> Replay:
    scan = load(ROOT / "logi/faza13_report_full.xml")
    start, end = datetime.fromisoformat(scan.started), datetime.fromisoformat(scan.ended)
    results = [((datetime.fromisoformat(f.found) - start).total_seconds(), f) for f in scan.findings]
    results.sort(key=lambda r: r[0])
    log = (ROOT / "logi/faza13_scanwatch.log").read_text(encoding="utf-8")
    progress = [
        (
            (datetime.fromisoformat(when).replace(tzinfo=LOCAL) - start).total_seconds(),
            100 if status == "Done" else int(p),
        )
        for when, status, p in LINE.findall(log)
    ]
    return Replay(scan, start, (end - start).total_seconds(), results, progress)
