"""gvmreport: command line."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from gvmreport import __version__
from gvmreport.compare import compare
from gvmreport.model import DEFAULT_QOD, LEVELS, Finding, Scan, count_levels, qod_meaning, ranked, select, unique
from gvmreport.parse import ReportError, load
from gvmreport.plan import assign, plan
from gvmreport.ports import compare_ports, read_nmap
from gvmreport.tables import shorten, table


def chosen(scan: Scan, a: argparse.Namespace) -> list[Finding]:
    found = select(scan.findings, a.min_qod, getattr(a, "log", False))
    return ranked(found if getattr(a, "all", False) else unique(found))


def cmd_summary(a: argparse.Namespace) -> int:
    scan = load(a.report)
    weak = select(scan.findings)
    sets = {
        "scan": scan.total,
        "file": scan.by_level(),
        "once": count_levels(unique(scan.findings)),
        f"QoD {DEFAULT_QOD}+": count_levels(unique(select(scan.findings, DEFAULT_QOD, log=True))),
    }
    print(f"{scan.task}, {scan.started} to {scan.ended}\nfilter of the export: {scan.filter}\n")
    rows = [[level, *(s.get(level, 0) for s in sets.values())] for level in LEVELS]
    rows.append(["all", *(sum(s.values()) for s in sets.values())])
    rows.append(["without Log", *(sum(s.values()) - s.get("Log", 0) for s in sets.values())])
    print(table(["class", *sets], rows, a.markdown))
    print("\nHow sure the scanner is (without Log, every weakness once)")
    qods = Counter(f.qod for f in unique(weak))
    rows = [[q, n, qod_meaning(q)] for q, n in sorted(qods.items(), reverse=True)]
    print(("\n" if a.markdown else "") + table(["QoD", "findings", "meaning"], rows, a.markdown) + "\n")
    for level, n in scan.missing_levels().items():
        gap = f"the scan found {n} results of the class {level}, none is in this file"
        print(f"WARNING: {gap}. Export again with levels=chmlg.")
    for e in scan.errors:
        print(f"NOT TESTED ({e.host}, {e.text.removeprefix('NVT ').rstrip('.')}): {shorten(e.name, 52)}")
    return 0


def cmd_list(a: argparse.Namespace) -> int:
    found = chosen(load(a.report), a)
    rows = [
        [f.level, f"{f.severity:.1f}", f.qod, f.port, shorten(f.name, a.width), assign(f).id]
        for f in found[: a.top or None]
    ]
    print(table(["class", "CVSS", "QoD", "port", "finding", "repair"], rows, a.markdown))
    return 0


def cmd_cves(a: argparse.Namespace) -> int:
    best: dict[str, list[Finding]] = {}
    for f in chosen(load(a.report), a):
        for cve in f.cves:
            best.setdefault(cve, []).append(f)
    rows = [
        [c, f"{fs[0].severity:.1f}", fs[0].qod, fs[0].host, fs[0].port, shorten(fs[0].name, a.width)]
        for c, fs in best.items()
    ]
    print(table(["CVE", "CVSS", "QoD", "host", "port", "finding"], rows[: a.top or None], a.markdown))
    return 0


def cmd_hosts(a: argparse.Namespace) -> int:
    places: dict[tuple[str, str], list[Finding]] = {}
    for f in chosen(load(a.report), a):
        places.setdefault((f.host, f.port), []).append(f)
    rows = [
        [h, p, *(count_levels(fs)[level] for level in LEVELS[:4]), len(fs), f"{fs[0].severity:.1f}"]
        for (h, p), fs in sorted(places.items(), key=lambda x: -len(x[1]))
    ]
    print(table(["host", "port", *LEVELS[:4], "all", "worst"], rows[: a.top or None], a.markdown))
    return 0


def cmd_plan(a: argparse.Namespace) -> int:
    scan = load(a.report)
    items = plan(chosen(scan, a))[: a.top or None]
    rows, sure, total = [], 0, 0
    for n, i in enumerate(items, 1):
        sure, total = sure + i.sure, total + len(i.findings)
        rows.append([n, i.repair.title, i.sure, len(i.findings), f"{i.worst:.1f}", sure, total])
    print(table(["", "repair", f"QoD {DEFAULT_QOD}+", "all", "worst", "sure so far", "all so far"], rows, a.markdown))
    if a.steps:
        print()
        for n, i in enumerate(items, 1):
            print(f"{n}. {i.repair.title}: {i.repair.steps}.")
    print(
        "\nCalculated from the list of one scan. Whether a repair works is shown by a second scan and `gvmreport diff`."
    )
    for level, n in scan.missing_levels().items():
        if level != "Log":
            gap = f"{n} results of the class {level} are not in this file"
            print(f"WARNING: {gap}. What they need comes before this list.")
    return 0


def cmd_diff(a: argparse.Namespace) -> int:
    d = compare(load(a.before), load(a.after), a.min_qod)
    for w in d.warnings:
        print(f"WARNING: {w}")
    sets = {"new": d.new, "gone": d.gone, "same": d.same, "changed": [y for _, y in d.changed]}
    counts = {name: count_levels(fs) for name, fs in sets.items()}
    rows = [[level, *(c[level] for c in counts.values())] for level in LEVELS[:4]]
    print("\n" + table(["class", *sets], [*rows, ["all", *map(len, sets.values())]], a.markdown))
    if d.new or d.gone:
        print()
    for f in d.new[: a.top or None]:
        print(f"new   {f.severity:4.1f}  {f.port:12}  {shorten(f.name, a.width)}")
    for f in d.gone[: a.top or None]:
        print(f"gone  {f.severity:4.1f}  {f.port:12}  {shorten(f.name, a.width)}")
    return 1 if d.new else 0


def cmd_ports(a: argparse.Namespace) -> int:
    services = read_nmap(a.nmap)
    both, nmap, gvm = compare_ports(services, load(a.report))
    known = {s.port: s for s in services}
    rows = [
        [
            p,
            "yes" if p in known else "no",
            "yes" if p not in nmap else "no",
            known[p].name if p in known else "",
            shorten(known[p].version, a.width) if p in known else "",
        ]
        for p in sorted({*both, *nmap, *gvm})
    ]
    print(table(["port", "nmap", "scanner", "service", "version"], rows, a.markdown))
    print(f"\n{len(both)} in both lists, only nmap: {nmap}, only the scanner: {gvm}")
    return 0


def cmd_json(a: argparse.Namespace) -> int:
    scan = load(a.report)
    print(
        json.dumps(
            {
                "id": scan.id,
                "task": scan.task,
                "started": scan.started,
                "ended": scan.ended,
                "filter": scan.filter,
                "total": scan.total,
                "findings": [
                    {**asdict(f), "level": f.level, "repair": assign(f).id} for f in chosen(scan, a)[: a.top or None]
                ],
            },
            indent=1,
        )
    )
    return 0


def cmd_charts(a: argparse.Namespace) -> int:
    from gvmreport.charts import save

    for path in save(load(a.report), a.out):
        print(path)
    return 0


def cmd_scan(a: argparse.Namespace) -> int:
    from gvmreport.scan import Gmp, gvm_cli, run

    password = os.environ.get("GVM_PASSWORD", "")
    if not password:
        print("GVM_PASSWORD is not set, `make scan` reads it from lab/.env", file=sys.stderr)
        return 2
    print(run(Gmp(gvm_cli(a.compose.split(), "admin", password)), a.host, a.out, a.every))
    return 0


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="gvmreport", description="Reads XML reports of the Greenbone scanner.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command", required=True)

    def command(name, run, text, report=True, choose=True):
        c = sub.add_parser(name, help=text, description=text)
        c.set_defaults(run=run)
        if report:
            c.add_argument("report", type=Path)
        c.add_argument("--markdown", action="store_true", help="tables for Markdown")
        c.add_argument("--width", type=int, default=70, help="longest name of a finding")
        if choose:
            c.add_argument(
                "--min-qod", type=int, default=0, metavar="PERCENT", help="only findings that are at least this sure"
            )
            c.add_argument("--top", type=int, default=0, metavar="N", help="only the first N")
        return c

    command("summary", cmd_summary, "counts by class, how sure they are, what is missing in the file", choose=False)
    for name, run, text in (
        ("list", cmd_list, "findings, the worst first"),
        ("json", cmd_json, "findings for other programs"),
    ):
        c = command(name, run, text)
        c.add_argument("--all", action="store_true", help="keep repetitions for other names of the same host")
        c.add_argument("--log", action="store_true", help="with results of the class Log")
    command("cves", cmd_cves, "CVE numbers and where they are")
    command("hosts", cmd_hosts, "counts by host and port")
    command("plan", cmd_plan, "repairs in the order of work").add_argument(
        "--steps", action="store_true", help="what to do"
    )
    c = command("diff", cmd_diff, "two scans, exit code 1 when something new appeared", report=False)
    c.add_argument("before", type=Path)
    c.add_argument("after", type=Path)
    c = command("ports", cmd_ports, "open ports of nmap against the scanner", report=False, choose=False)
    c.add_argument("nmap", type=Path)
    c.add_argument("report", type=Path)
    command("charts", cmd_charts, "three charts as PNG", choose=False).add_argument(
        "--out", type=Path, default=Path("out")
    )
    c = command("scan", cmd_scan, "scan a target of the laboratory and save the report", report=False, choose=False)
    c.add_argument("--host", default="metasploitable")
    c.add_argument("--out", type=Path, default=Path("out/report.xml"))
    c.add_argument("--every", type=float, default=60, metavar="SECONDS")
    c.add_argument("--compose", default="docker compose -f lab/upstream/compose.yaml -f lab/greenbone.yaml")
    return p


def main(argv: Sequence[str] | None = None) -> int:
    a = parser().parse_args(argv)
    try:
        return a.run(a)
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 0
    except (ReportError, OSError, RuntimeError) as e:
        print(f"gvmreport: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
