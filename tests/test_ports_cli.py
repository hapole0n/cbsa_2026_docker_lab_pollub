import json

import pytest

from gvmreport.cli import main
from gvmreport.ports import compare_ports, read_nmap
from gvmreport.tables import table

FULL = "logi/faza13_report_full.xml"


def test_nmap_output_of_december(root, full):
    services = read_nmap(root / "logi/faza06_full.txt")
    assert len(services) == 21
    assert {s.port: s.version for s in services}[2121] == "ProFTPD 1.3.1"
    assert {s.port: s.version for s in services}[513] == ""
    both, nmap, gvm = compare_ports(services, full)
    assert gvm == [3632, 6697, 8787]
    assert nmap == [5900, 6000, 6667, 8009, 8180]
    assert len(both) == 16


def test_nmap_xml(tmp_path):
    p = tmp_path / "n.xml"
    p.write_text("""<?xml version="1.0"?><!DOCTYPE nmaprun><nmaprun><host><ports>
    <port protocol="tcp" portid="22"><state state="open"/><service name="ssh" product="OpenSSH" version="9.2"/></port>
    <port protocol="tcp" portid="23"><state state="closed"/></port></ports></host></nmaprun>""")
    (ssh,) = read_nmap(p)
    assert (ssh.port, ssh.name, ssh.version) == (22, "ssh", "OpenSSH 9.2")


@pytest.mark.parametrize("command", ["summary", "list", "cves", "hosts", "plan"])
def test_commands(root, capsys, command):
    assert main([command, str(root / FULL)]) == 0
    assert "8.8" in capsys.readouterr().out or command == "summary"


@pytest.mark.parametrize("command", ["list", "cves", "hosts", "plan"])
def test_top_cuts_every_table(root, capsys, command):
    main([command, str(root / FULL), "--top", "2", "--markdown"])
    rows = [line for line in capsys.readouterr().out.splitlines() if line.startswith("|")]
    assert len(rows) == 4  # head, line, two rows


def test_summary_ends_its_table_with_the_numbers_of_the_readme(root, capsys):
    main(["summary", str(root / FULL)])
    lines = capsys.readouterr().out.splitlines()
    (row,) = [line.split() for line in lines if line.startswith("without Log")]
    assert row[2:] == ["449", "352", "310", "55"]


def test_plan_says_what_it_does_not_know(root, capsys, tmp_path):
    main(["plan", str(root / FULL)])
    assert "97 results of the class Critical are not in this file" in capsys.readouterr().out
    main(["plan", str(root / "logi/faza13_report.xml")])
    out = capsys.readouterr().out
    assert "Critical" in out
    assert "class Log" not in out


def test_summary_warns(root, capsys):
    main(["summary", str(root / FULL)])
    out = capsys.readouterr().out
    assert "97 results of the class Critical" in out
    assert "Ingreslock" in out


def test_json(root, capsys):
    main(["json", str(root / FULL), "--min-qod", "70"])
    data = json.loads(capsys.readouterr().out)
    assert len(data["findings"]) == 55
    main(["json", str(root / FULL), "--top", "3"])
    assert len(json.loads(capsys.readouterr().out)["findings"]) == 3
    assert data["total"]["Critical"] == 97


def test_diff_exit_code_says_something_new(root, capsys):
    short = "logi/faza13_report.xml"
    assert main(["diff", str(root / FULL), str(root / short)]) == 0
    assert main(["diff", str(root / short), str(root / FULL)]) == 1
    assert "WARNING" in capsys.readouterr().out


def test_missing_file(capsys):
    assert main(["summary", "nothing.xml"]) == 2
    assert "nothing.xml" in capsys.readouterr().err


def test_markdown_escapes():
    assert table(["a", "b"], [["x|y", 1]], markdown=True).splitlines()[1:] == ["| --- | ---: |", "| x\\|y | 1 |"]
