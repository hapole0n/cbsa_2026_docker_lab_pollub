"""The parser against the counts that the scanner itself wrote into the reports."""

import re

import pytest

from gvmreport.model import DEFAULT_QOD, level_of, qod_meaning, select, unique
from gvmreport.parse import ReportError, load


def test_counts_of_the_scanner(full):
    raw = {"Critical": 0, "High": 115, "Medium": 211, "Low": 26, "Log": 152}
    assert full.by_level() == raw
    assert full.total == {**raw, "Critical": 97}
    assert sum(full.total.values()) == 601


def test_short_export(short):
    assert short.by_level() == {"Critical": 0, "High": 14, "Medium": 66, "Low": 9, "Log": 0}


def test_class_from_the_number_agrees_with_the_word_in_the_file(root, full):
    text = (root / "logi/faza13_report_full.xml").read_text(encoding="utf-8")
    words = dict(re.findall(r'<result id="([^"]+)">.*?<threat>(\w+)</threat>', text, re.DOTALL))
    assert len(words) == 504
    assert {f.id: f.level for f in full.findings} == words


@pytest.mark.parametrize(
    ("score", "level"),
    [
        (10, "Critical"),
        (9, "Critical"),
        (8.9, "High"),
        (7, "High"),
        (6.9, "Medium"),
        (4, "Medium"),
        (3.9, "Low"),
        (0.1, "Low"),
        (0, "Log"),
    ],
)
def test_borders_of_the_classes(score, level):
    assert level_of(score) == level


@pytest.mark.parametrize(
    ("qod", "word"),
    [(100, "itself"), (99, "itself"), (97, "packages"), (80, "reliable"), (30, "backported"), (1, "backported")],
)
def test_meaning_of_the_quality_of_detection(qod, word):
    assert word in qod_meaning(qod)


def test_a_version_banner_is_below_the_default_limit(full):
    assert {f.qod for f in full.findings if "backported" in qod_meaning(f.qod)} == {30}
    assert DEFAULT_QOD == 70


def test_missing_critical_is_noticed(full, short):
    assert full.missing_levels() == {"Critical": 97}
    assert short.missing_levels() == {"Critical": 97, "Log": 152}


def test_short_export_is_a_part_of_the_full_one(full, short):
    a, b = {f.id: f for f in full.findings}, {f.id: f for f in short.findings}
    assert b.keys() <= a.keys()
    assert {i for i, f in a.items() if f.qod >= 70 and f.severity > 0} == b.keys()


def test_every_weakness_once(full):
    weak = select(full.findings)
    once = unique(weak)
    assert (len(weak), len(once)) == (352, 310)
    assert len({f.key for f in once}) == len(once)
    assert unique(once) == once
    assert {f.key for f in weak} == {f.key for f in once}


def test_one_finding_in_detail(full):
    f = next(f for f in full.findings if f.name == "The rlogin service is running")
    assert (f.host, f.port, f.port_number, f.severity, f.qod) == ("172.20.0.2", "513/tcp", 513, 7.5, 80)
    assert f.solution == "Disable the rlogin service and use alternatives like SSH instead."
    assert f.solution_type == "Mitigation"
    assert f.summary == "This remote host is running a rlogin service."
    assert f.found == "2026-12-04T21:50:40Z"


def test_every_result_was_found_while_the_scan_ran(full):
    """The times are ISO strings in UTC, so they can be compared as text."""
    assert all(full.started < f.found < full.ended for f in full.findings)


def test_cve_numbers(full):
    numbers = {c for f in full.findings for c in f.cves}
    assert len(numbers) == 160
    assert next(f for f in full.findings if "CVE-2021-44142" in f.name).cves == ("CVE-2021-44142",)


def test_tests_that_did_not_finish(full):
    assert len(full.errors) == 3
    assert any("Ingreslock" in e.name for e in full.errors)


@pytest.mark.parametrize("text", ["", "no xml", "<a/>", "<report id='1'/>"])
def test_other_files_are_refused(tmp_path, text):
    p = tmp_path / "x.xml"
    p.write_text(text)
    with pytest.raises(ReportError):
        load(p)


def test_entities_are_refused(tmp_path):
    p = tmp_path / "x.xml"
    p.write_text('<!DOCTYPE r [<!ENTITY a "aaaa">]><report><results/></report>')
    with pytest.raises(ReportError, match="refused"):
        load(p)


def test_report_from_the_web_interface(tmp_path):
    """There the report is not wrapped into get_reports_response, and CVE numbers are references."""
    p = tmp_path / "web.xml"
    p.write_text("""<report id="o"><report id="i"><results><result id="r"><name>X</name>
    <host>10.0.0.1<hostname>h</hostname></host>
    <port>general/tcp</port>
    <nvt oid="1"><tags>summary=a|b|solution=c</tags><refs><ref type="cve" id="CVE-2020-0001"/></refs></nvt>
    <severity>9.8</severity><qod><value>97</value></qod></result></results></report></report>""")
    scan = load(p)
    f = scan.findings[0]
    assert (scan.id, f.level, f.port_number, f.cves) == ("i", "Critical", None, ("CVE-2020-0001",))
    assert (f.summary, f.solution) == ("a|b", "c")
