"""Numbers of the README: writes results.json and the list of findings in docs/FIXES.md. Run: python tools/results.py"""

import json
import re
from datetime import datetime
from pathlib import Path

from replay import replay

from gvmreport.compare import compare
from gvmreport.model import DEFAULT_QOD, count_levels, qod_meaning, ranked, select, unique
from gvmreport.parse import load
from gvmreport.plan import assign, plan
from gvmreport.ports import compare_ports, read_nmap
from gvmreport.tables import table

ROOT = Path(__file__).resolve().parent.parent


def hour() -> dict:
    """When the results came: the first weakness, the busiest seven minutes, the rest after minute 33."""
    r = replay()
    minutes = [when / 60 for when, _ in r.results]
    many, start = max((sum(a / 10 <= m < a / 10 + 7 for m in minutes), a / 10) for a in range(600))
    return {
        "minutes": round(r.seconds / 60, 1),
        "first_weakness_after_minutes": round(min(when for when, f in r.results if f.severity > 0) / 60, 1),
        "busiest_seven_minutes": {"from_minute": start, "results": many, "of": len(minutes)},
        "results_after_minute_33": sum(m > 33 for m in minutes),
    }


def repeated(weak: list) -> dict:
    """Why the same weakness stands in the list twice: a second name of the host or a second copy of a library."""
    names: dict = {}
    for f in weak:
        names.setdefault(f.key, []).append(f.hostname)
    again = [n for n in names.values() if len(n) > 1]
    return {
        "all": sum(len(n) - 1 for n in again),
        "second_name_of_the_host": sum(len(set(n)) - 1 for n in again),
        "second_copy": sum(len(n) - len(set(n)) for n in again),
    }


def laboratory() -> dict:
    """Size of the Greenbone images and the time of the first loading of the feeds, from the logs of that evening."""
    images = re.findall(
        r"^community/\S+\s+\S+\s+([\d.]+)(GB|MB)", (ROOT / "logi/faza12_images.txt").read_text(), re.MULTILINE
    )
    log = (ROOT / "logi/faza12_feedsync.log").read_text(encoding="utf-8")
    first, *_, last = [datetime.fromisoformat(x) for x in re.findall(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d", log)]
    return {
        "greenbone_images": len(images),
        "gigabytes": round(sum(float(n) * (1 if unit == "GB" else 0.001) for n, unit in images), 1),
        "first_loading_of_the_feeds_minutes": round((last - first).total_seconds() / 60),
        "critical_with_qod_70_on_the_web_page": {"results": 14, "read_from": "zrzuty/faza13_report_results.png"},
    }


def main() -> None:
    full, short = load(ROOT / "logi/faza13_report_full.xml"), load(ROOT / "logi/faza13_report.xml")
    weak = select(full.findings)
    once = unique(weak)
    sure = ranked(select(once, DEFAULT_QOD))
    items = plan(once)
    both, nmap, gvm = compare_ports(read_nmap(ROOT / "logi/faza06_full.txt"), full)
    d = compare(full, short)
    qods = sorted({f.qod for f in once}, reverse=True)
    results = {
        "source": {
            "report": "logi/faza13_report_full.xml",
            "started": full.started,
            "ended": full.ended,
            "filter": full.filter,
        },
        "counted_by_the_scan": {**full.total, "all": sum(full.total.values())},
        "missing_in_the_export": full.missing_levels(),
        "in_the_file_without_log": {**count_levels(weak), "all": len(weak)},
        "repeated": repeated(weak),
        "once": {**count_levels(once), "all": len(once)},
        "once_and_sure": {**count_levels(sure), "all": len(sure)},
        "by_quality_of_detection": [
            {"qod": q, "findings": sum(f.qod == q for f in once), "meaning": qod_meaning(q)} for q in qods
        ],
        "highest_severity_sure": max(f.severity for f in sure),
        "highest_severity_not_sure": max(f.severity for f in once if f.qod < DEFAULT_QOD),
        "above_the_worst_sure_one": {
            "findings": sum(f.severity > max(s.severity for s in sure) for f in once),
            "qod": sorted({f.qod for f in once if f.severity > max(s.severity for s in sure)}),
        },
        "active_check_95_and_more": sum(f.qod >= 95 for f in once),
        "hour": hour(),
        "laboratory": laboratory(),
        "cve_numbers": len({c for f in full.findings for c in f.cves}),
        "tests_that_timed_out": [e.name for e in full.errors],
        "plan": [
            {
                "repair": i.repair.id,
                "sure": i.sure,
                "all": len(i.findings),
                "worst": i.worst,
                "worst_sure": i.worst_sure,
            }
            for i in items
        ],
        "ports": {"both": both, "only_nmap": nmap, "only_scanner": gvm},
        "difference_of_the_two_exports": {
            "gone": len(d.gone),
            "same": len(d.same),
            "new": len(d.new),
            "warnings": d.warnings,
        },
    }
    (ROOT / "results.json").write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8", newline="\n")

    rows = [[f"{f.severity:.1f}", f.qod, f.port, f.name, assign(f).title] for f in sure]
    page = ROOT / "docs/FIXES.md"
    text = page.read_text(encoding="utf-8")
    head, tail = text.split("<!-- findings:start -->")[0], text.split("<!-- findings:end -->")[1]
    made = table(["CVSS", "QoD", "port", "finding", "repair"], rows, markdown=True)
    page.write_text(
        f"{head}<!-- findings:start -->\n{made}\n<!-- findings:end -->{tail}", encoding="utf-8", newline="\n"
    )
    print(f"results.json, docs/FIXES.md: {len(rows)} findings")


if __name__ == "__main__":
    main()
