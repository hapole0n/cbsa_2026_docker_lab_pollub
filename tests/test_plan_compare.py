from dataclasses import replace

import pytest

from gvmreport.charts import funnel
from gvmreport.cli import main
from gvmreport.compare import compare
from gvmreport.model import select, unique
from gvmreport.parse import load
from gvmreport.plan import OTHER, REPAIRS, assign, plan


def test_every_finding_belongs_to_exactly_one_repair(full):
    once = unique(select(full.findings))
    items = plan(once)
    assert sorted(f.id for i in items for f in i.findings) == sorted(f.id for f in once)
    assert OTHER not in [i.repair for i in items]
    assert {i.repair.id for i in items} == {r.id for r in REPAIRS}


def test_special_rules_before_general_ones(full):
    by_name = {f.name: assign(f).id for f in full.findings}
    assert by_name["rsh Unencrypted Cleartext Login"] == "legacy-login"
    assert by_name["SSL/TLS: Certificate Expired"] == "tls"
    assert by_name["Check if Mailserver answer to VRFY and EXPN requests"] == "smtp"
    assert by_name["phpinfo() Output Reporting (HTTP)"] == "webapps"
    assert by_name["Anonymous FTP Login Reporting"] == "ftp"
    assert all(r == "php" for n, r in by_name.items() if n.startswith("PHP "))


def test_order_of_work(full):
    items = plan(unique(select(full.findings)))
    first = [i.worst_sure >= 7 for i in items]
    assert first == sorted(first, reverse=True)
    assert sum(i.sure for i in items) == 55


def test_scan_against_itself(full):
    d = compare(full, full)
    assert (len(d.same), d.new, d.gone, d.changed) == (310, [], [], [])


def test_the_two_exports_only_look_like_progress(full, short):
    d = compare(full, short)
    assert (len(d.gone), len(d.same), len(d.new)) == (255, 55, 0)
    assert any("same scan" in w for w in d.warnings)
    assert any("filters differ" in w for w in d.warnings)
    fair = compare(full, short, min_qod=70)
    assert (len(fair.gone), len(fair.same)) == (0, 55)


def test_a_repaired_service_disappears(full):
    """A made-up second scan: rlogin is gone, one finding got worse, one is new."""
    weak = unique(select(full.findings))
    rlogin = next(f for f in weak if f.port_number == 513)
    worse = next(f for f in weak if f.port_number == 23)
    after = replace(full, id="second", findings=[f for f in weak if f not in (rlogin, worse)])
    after.findings += [replace(worse, severity=9.1), replace(rlogin, oid="0.0", port="8443/tcp")]
    d = compare(full, after)
    assert d.gone == [rlogin]
    assert [f.port for f in d.new] == ["8443/tcp"]
    assert [(a.severity, b.severity) for a, b in d.changed] == [(4.8, 9.1)]
    assert not any("same scan" in w for w in d.warnings)


def test_funnel_gets_narrower(full):
    assert [sum(c.values()) for _, c in funnel(full)] == [601, 352, 310, 55]


CLEAN = """<report id="o"><report id="i"><results></results>
<result_count><high><full>0</full></high></result_count></report></report>"""


@pytest.mark.parametrize("command", ["summary", "list", "cves", "hosts", "plan", "json", "charts"])
def test_a_report_without_findings(tmp_path, command):
    p = tmp_path / "clean.xml"
    p.write_text(CLEAN)
    if command == "charts":
        pytest.importorskip("matplotlib")
    assert main([command, str(p), *(["--out", str(tmp_path)] if command == "charts" else [])]) == 0


def test_a_silent_machine_is_not_taken_for_a_repaired_one(full, tmp_path):
    p = tmp_path / "clean.xml"
    p.write_text(CLEAN)
    d = compare(full, load(p))
    assert len(d.gone) == 310
    assert any("172.20.0.2, check that the machine was on" in w for w in d.warnings)
