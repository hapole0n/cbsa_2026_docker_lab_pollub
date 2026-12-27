"""XML of a report to objects. Reads the answer of get_reports as well as a report downloaded in the web interface."""

from __future__ import annotations

import re
from pathlib import Path
from xml.etree.ElementTree import Element, ParseError

from defusedxml import DefusedXmlException
from defusedxml.ElementTree import parse as safe_parse

from gvmreport.model import Finding, Scan, ScanError

CVE = re.compile(r"CVE-\d{4}-\d{4,7}")
#: Names of the counters in result_count; hole, warning and info are the older names.
COUNTERS = {
    "Critical": ("critical",),
    "High": ("high", "hole"),
    "Medium": ("medium", "warning"),
    "Low": ("low", "info"),
    "Log": ("log",),
}


class ReportError(ValueError):
    """The file is not a report of the scanner."""


def _text(node: Element | None, path: str = ".") -> str:
    found = node.find(path) if node is not None else None
    return (found.text or "").strip() if found is not None else ""


def _tags(nvt: Element) -> dict[str, str]:
    """The field tags is one string: name=value|name=value. Only known names begin a new value."""
    names = "cvss_base_vector|summary|insight|affected|impact|solution|vuldetect|solution_type"
    parts = re.split(rf"(?:^|\|)({names})=", _text(nvt, "tags"))
    return {name: value.strip() for name, value in zip(parts[1::2], parts[2::2], strict=True)}


def _finding(node: Element) -> Finding:
    nvt = node.find("nvt")
    if nvt is None:
        raise ReportError(f"result {node.get('id')} has no nvt")
    tags = _tags(nvt)
    listed = [r.get("id", "") for r in nvt.findall("refs/ref") if r.get("type") == "cve"]
    written = CVE.findall(" ".join([_text(nvt, "name"), *tags.values(), _text(node, "description")]))
    solution = nvt.find("solution")
    return Finding(
        id=node.get("id", ""),
        oid=nvt.get("oid", ""),
        name=_text(node, "name"),
        host=_text(node, "host"),
        hostname=_text(node, "host/hostname"),
        port=_text(node, "port"),
        severity=float(_text(node, "severity") or 0),
        qod=int(_text(node, "qod/value") or 0),
        family=_text(nvt, "family"),
        cves=tuple(sorted({*listed, *written})),
        solution_type=solution.get("type", "") if solution is not None else tags.get("solution_type", ""),
        solution=(_text(solution) if solution is not None else "") or tags.get("solution", ""),
        summary=tags.get("summary", ""),
        found=_text(node, "creation_time"),
    )


def _total(report: Element) -> dict[str, int]:
    counts = report.find("result_count")
    if counts is None:
        return {}
    out = {}
    for level, names in COUNTERS.items():
        value = next((t for n in names if (t := _text(counts, f"{n}/full"))), "")
        if value:
            out[level] = int(value)
    return out


def load(path: str | Path) -> Scan:
    path = Path(path)
    try:
        root = safe_parse(path, forbid_dtd=True).getroot()
    except ParseError as e:
        raise ReportError(f"{path.name}: not XML ({e})") from e
    except DefusedXmlException as e:
        raise ReportError(f"{path.name}: refused, the file brings its own entities ({e})") from e
    report = next((r for r in root.iter("report") if r.find("results") is not None), None)
    if report is None:
        raise ReportError(f"{path.name}: no report with results inside")
    return Scan(
        id=report.get("id", ""),
        task=_text(report, "task/name"),
        started=_text(report, "scan_start"),
        ended=_text(report, "scan_end"),
        filter=_text(report, "filters/term"),
        findings=[_finding(r) for r in report.findall("results/result")],
        total=_total(report),
        errors=[
            ScanError(_text(e, "host"), _text(e, "port"), _text(e, "nvt/name"), _text(e, "description"))
            for e in report.findall("errors/error")
        ],
        source=path.name,
    )
