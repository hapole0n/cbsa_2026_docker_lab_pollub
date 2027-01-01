"""lab/lab.sh with a stand-in for docker and curl: which commands it gives and what it does with the answers."""

import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from gvmreport.parse import load
from gvmreport.ports import read_nmap

DOCKER = """#!{python}
import json, os, sys
args, command = sys.argv[1:], os.environ.get("GMP_COMMAND", "")
with open(os.environ["CALLS"], "a") as f:
    f.write(json.dumps(args) + "\\n")
if args[0] == "version":
    print(os.environ.get("ENGINE", "28.1.1"))
elif "nmap" in args:
    print('<?xml version="1.0"?><!DOCTYPE nmaprun><nmaprun><host><ports><port protocol="tcp" portid="6697">'
          '<state state="open"/><service name="irc"/></port></ports></host></nmaprun>')
elif "gvm-tools" in args:
    assert os.environ["GMP_PASSWORD"] and os.environ["GMP_USER"] == "admin"
    if "<get_reports" in command:
        print(open(os.environ["REPORT"], encoding="utf-8").read())
    elif "<get_tasks" in command:
        print('<get_tasks_response status="200"><task><status>Done</status>'
              '<progress>-1</progress></task></get_tasks_response>')
    elif "<start_task" in command:
        print('<start_task_response status="202"><report_id>r</report_id></start_task_response>')
    else:
        print('<create_response status="201" id="x"/>')
"""
CURL = """#!{python}
import sys
open(sys.argv[sys.argv.index("-o") + 1], "w").write("services: {{}}")
"""


@pytest.fixture
def lab(root, tmp_path):
    """A copy of the laboratory, so the test writes nothing into the repository."""
    shutil.copytree(root / "lab", tmp_path / "lab", ignore=shutil.ignore_patterns("upstream", ".env", "*.lock.yaml"))
    programs = tmp_path / "programs"
    programs.mkdir()
    for name, text in (("docker", DOCKER), ("curl", CURL)):
        (programs / name).write_text(text.format(python=sys.executable))
        (programs / name).chmod(0o755)
    env = {
        **os.environ,
        "PATH": os.pathsep.join([str(programs), str(Path(sys.executable).parent), os.environ["PATH"]]),
        "CALLS": str(tmp_path / "calls"),
        "REPORT": str(root / "logi/faza13_report_full.xml"),
    }

    def run(*args, **more):
        r = subprocess.run(
            [tmp_path / "lab/lab.sh", *args], env=env | more, capture_output=True, text=True, check=False
        )
        calls = tmp_path / "calls"
        r.calls = [json.loads(line) for line in calls.read_text().splitlines()] if calls.exists() else []
        r.calls = [c for c in r.calls if c[0] != "version"]
        return r

    run.folder = tmp_path
    return run


def test_up_builds_and_waits(lab):
    r = lab("up")
    assert r.returncode == 0, r.stderr
    assert r.calls == [["compose", "-f", "lab/compose.yaml", "up", "-d", "--build", "--wait"]]


@pytest.mark.parametrize("engine", ["27.5.1", "20.10.24", "9.1", "", "dev"])
@pytest.mark.parametrize("command", ["up", "view"])
def test_an_engine_without_the_isolated_mode_starts_nothing(lab, command, engine):
    r = lab(command, ENGINE=engine)
    assert r.returncode == 1
    assert "28 or newer is needed" in r.stderr
    assert r.calls == []


@pytest.mark.parametrize("engine", ["28.0.0", "29.10.2", "30.0.0-rc.1", "100.1"])
def test_newer_engines_are_accepted(lab, engine):
    assert lab("up", ENGINE=engine).returncode == 0


def test_passwords_are_random_and_private(lab):
    assert lab("env").returncode == 0
    path = lab.folder / "lab/.env"
    first = path.read_text()
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    words = dict(line.split("=") for line in first.splitlines())
    assert set(words) == {"GVM_PASSWORD", "WORDPRESS_DB_PASSWORD"}
    assert all(len(w) == 32 for w in words.values())
    assert len(set(words.values())) == 2
    lab("env")
    assert path.read_text() == first


def test_inventory_asks_for_all_ports(lab):
    r = lab("inventory")
    assert r.returncode == 0, r.stderr
    assert "-p-" in r.calls[0]
    assert [s.port for s in read_nmap(lab.folder / "out/nmap.xml")] == [6697]


def test_a_changed_file_of_greenbone_is_refused(lab):
    r = lab("fetch")
    assert r.returncode == 1
    assert "not the expected one" in r.stderr
    assert not list((lab.folder / "lab/upstream").iterdir())
    assert r.calls == []


def test_scan_from_the_script_to_the_report(lab):
    lab("env")
    r = lab("scan")
    assert r.returncode == 0, r.stderr
    (path,) = (lab.folder / "out").glob("*.xml")
    assert len(load(path).findings) == 504
    password = (lab.folder / "lab/.env").read_text().split("=")[1].split()[0]
    assert len(r.calls) == 5
    assert all(
        c[:6] == ["compose", "-f", "lab/upstream/compose.yaml", "-f", "lab/greenbone.yaml", "run"] for c in r.calls
    )
    assert password not in json.dumps(r.calls)


def test_scan_before_the_scanner_says_what_is_missing(lab):
    r = lab("scan")
    assert r.returncode == 1
    assert "make scanner" in r.stderr
    assert r.calls == []


def test_scan_of_another_address_sends_nothing(lab):
    lab("env")
    r = lab("scan", "example.com")
    assert r.returncode == 2
    assert "not a target of this laboratory" in r.stderr
    assert r.calls == []
