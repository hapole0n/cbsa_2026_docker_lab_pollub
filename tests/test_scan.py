"""The order of commands against a stand-in for gvmd. A real server was not available for this version."""

import re

import pytest
from defusedxml.ElementTree import fromstring

from gvmreport.parse import load
from gvmreport.scan import EVERYTHING, Gmp, ScanFailed, run


class Gvmd:
    def __init__(self, root, end="Done"):
        self.sent, self.states = [], ["Requested", "Running", end]
        self.report = (root / "logi/faza13_report_full.xml").read_text(encoding="utf-8")

    def __call__(self, command):
        node = fromstring(command)
        self.sent.append(node)
        match node.tag:
            case "create_target":
                return '<create_target_response status="201" id="t1"/>'
            case "create_task":
                return '<create_task_response status="201" id="k1"/>'
            case "start_task":
                return '<start_task_response status="202"><report_id>r1</report_id></start_task_response>'
            case "get_tasks":
                return (
                    f'<get_tasks_response status="200"><task><status>{self.states.pop(0)}</status>'
                    "<progress>-1</progress></task></get_tasks_response>"
                )
            case "get_reports":
                return self.report
        raise AssertionError(node.tag)


def test_whole_scan(root, tmp_path):
    server, slept, told = Gvmd(root), [], []
    out = run(Gmp(server), "metasploitable", tmp_path / "out/r.xml", every=5, tell=told.append, sleep=slept.append)
    assert [n.tag for n in server.sent] == [
        "create_target",
        "create_task",
        "start_task",
        *["get_tasks"] * 3,
        "get_reports",
    ]
    assert server.sent[1].find("target").get("id") == "t1"
    assert server.sent[2].get("task_id") == "k1"
    assert server.sent[-1].get("report_id") == "r1"
    assert slept == [5, 5]
    assert told[-1].endswith("Done  0%")
    assert len(load(out).findings) == 504


def test_the_export_asks_for_all_classes_and_all_rows():
    terms = dict(t.split("=") for t in EVERYTHING.split())
    assert set(terms["levels"]) == set("chmlg")
    assert (terms["min_qod"], terms["rows"]) == ("0", "-1")


@pytest.mark.parametrize("host", ["example.com", "192.168.0.1", "metasploitable,10.0.0.0/8", "", "<x/>"])
def test_only_targets_of_the_laboratory(root, host):
    server = Gvmd(root)
    with pytest.raises(ScanFailed, match="not a target"):
        Gmp(server).create_target(host)
    assert server.sent == []


def test_stopped_scan(root, tmp_path):
    with pytest.raises(ScanFailed, match="Stopped"):
        run(Gmp(Gvmd(root, "Stopped")), "dvwa", tmp_path / "r.xml", tell=lambda _: None, sleep=lambda _: None)


def test_missing_scan_configuration_points_to_the_feeds():
    """In December the first loading took an hour and a half, before that gvmd does not know "Full and fast"."""
    answer = '<create_task_response status="404" status_text="Failed to find config"/>'
    with pytest.raises(ScanFailed, match="feeds may still be loading"):
        Gmp(lambda _: answer).create_task("a", "b")


def test_refusal_of_the_server():
    with pytest.raises(ScanFailed, match=re.escape("400 Bogus")):
        Gmp(lambda _: '<create_task_response status="400" status_text="Bogus"/>').create_task("a", "b")
