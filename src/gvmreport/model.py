"""What a report consists of: findings, the scan they belong to and the classes used for both."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field

LEVELS = ("Critical", "High", "Medium", "Low", "Log")

#: Quality of detection in percent and what it says, after the function qod_from_type in the source of gvmd.
QOD_MEANING = (
    (99, "the answer shows the weakness itself"),
    (98, "the answer shows the weak program or setting"),
    (97, "list of installed packages"),
    (95, "active check, wrong only in rare cases"),
    (80, "banner or version considered reliable"),
    (70, "analysis of the answer, not certain"),
    (50, "probe, something may stand in the way"),
    (0, "version banner that may hide a backported fix"),
)
DEFAULT_QOD = 70


def level_of(severity: float) -> str:
    """Class of a CVSS score. Older versions of gvmd have no Critical, therefore the number decides and not the word."""
    if severity >= 9:
        return "Critical"
    if severity >= 7:
        return "High"
    if severity >= 4:
        return "Medium"
    return "Low" if severity > 0 else "Log"


def qod_meaning(qod: int) -> str:
    return next(text for limit, text in QOD_MEANING if qod >= limit)


@dataclass(frozen=True)
class Finding:
    """One result of the scanner."""

    id: str
    oid: str
    name: str
    host: str
    hostname: str
    port: str
    severity: float
    qod: int
    family: str = ""
    cves: tuple[str, ...] = ()
    solution_type: str = ""
    solution: str = ""
    summary: str = ""
    found: str = ""

    @property
    def level(self) -> str:
        return level_of(self.severity)

    @property
    def key(self) -> tuple[str, str, str]:
        """The same weakness at the same place, whatever name the host was addressed by."""
        return self.host, self.port, self.oid

    @property
    def port_number(self) -> int | None:
        number = self.port.split("/")[0]
        return int(number) if number.isdigit() else None


@dataclass(frozen=True)
class ScanError:
    host: str
    port: str
    name: str
    text: str


@dataclass
class Scan:
    """A report: its findings after the filter of the export, and the counts before that filter."""

    id: str
    task: str
    started: str
    ended: str
    filter: str
    findings: list[Finding]
    total: dict[str, int] = field(default_factory=dict)
    errors: list[ScanError] = field(default_factory=list)
    source: str = ""

    def by_level(self) -> dict[str, int]:
        return count_levels(self.findings)

    def missing_levels(self) -> dict[str, int]:
        """Classes that the scan has and the exported file does not: they were cut off by the filter of the export."""
        here = self.by_level()
        return {level: n for level, n in self.total.items() if n and not here[level]}


def count_levels(findings: Iterable[Finding]) -> dict[str, int]:
    counts = Counter(f.level for f in findings)
    return {level: counts[level] for level in LEVELS}


def select(findings: Iterable[Finding], min_qod: int = 0, log: bool = False) -> list[Finding]:
    return [f for f in findings if f.qod >= min_qod and (log or f.severity > 0)]


def unique(findings: Iterable[Finding]) -> list[Finding]:
    """One finding per weakness and place, the surest one.

    The scanner repeats web and TLS checks for every name of a host, and a check of a library for every copy of it.
    """
    best: dict[tuple[str, str, str], Finding] = {}
    for f in findings:
        old = best.get(f.key)
        if old is None or (f.severity, f.qod) > (old.severity, old.qod):
            best[f.key] = f
    return list(best.values())


def ranked(findings: Iterable[Finding]) -> list[Finding]:
    return sorted(findings, key=lambda f: (-f.severity, -f.qod, f.port_number or 0, f.name))
