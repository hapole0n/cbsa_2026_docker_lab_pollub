"""Two reports side by side: what is new, what is gone, what changed. And a warning when they cannot be compared."""

from __future__ import annotations

from dataclasses import dataclass, field

from gvmreport.model import Finding, Scan, ranked, select, unique


@dataclass
class Difference:
    new: list[Finding]
    gone: list[Finding]
    same: list[Finding]
    changed: list[tuple[Finding, Finding]]
    warnings: list[str] = field(default_factory=list)


def filter_terms(term: str) -> dict[str, str]:
    """Only the words of the filter that decide which results are in the file."""
    pairs = dict(word.split("=", 1) for word in term.split() if "=" in word)
    return {k: pairs[k] for k in ("levels", "min_qod") if k in pairs}


def warnings(before: Scan, after: Scan) -> list[str]:
    out = []
    if before.id and before.id == after.id:
        out.append(
            "both files are exports of the same scan, a difference comes from the filter and not from a repair"
        )
    if filter_terms(before.filter) != filter_terms(after.filter):
        words = [" ".join(f"{k}={v}" for k, v in filter_terms(s.filter).items()) for s in (before, after)]
        out.append(f"the filters differ: {words[0]} and {words[1]}")
    for scan in (before, after):
        if missing := scan.missing_levels():
            cut = ", ".join(f"{n} {level}" for level, n in missing.items())
            out.append(f"{scan.source}: not in the file, but found by the scan: {cut}")
    old, new = {f.host for f in before.findings}, {f.host for f in after.findings}
    for scan, silent in ((after, old - new), (before, new - old)):
        if silent:
            out.append(f"{scan.source} has nothing about {', '.join(sorted(silent))}, check that the machine was on")
    return out


def compare(before: Scan, after: Scan, min_qod: int = 0) -> Difference:
    a = {f.key: f for f in unique(select(before.findings, min_qod))}
    b = {f.key: f for f in unique(select(after.findings, min_qod))}
    common = [(a[k], b[k]) for k in a.keys() & b.keys()]
    return Difference(
        new=ranked(b[k] for k in b.keys() - a.keys()),
        gone=ranked(a[k] for k in a.keys() - b.keys()),
        same=ranked(y for x, y in common if x.severity == y.severity),
        changed=sorted((p for p in common if p[0].severity != p[1].severity), key=lambda p: -p[1].severity),
        warnings=warnings(before, after),
    )
