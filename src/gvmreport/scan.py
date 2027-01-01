"""Starts a scan of the laboratory target over GMP and fetches the whole report.

The commands go through gvm-cli in the container gvm-tools, so nothing has to be installed and no port is opened.
"""

from __future__ import annotations

import os
import subprocess
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from xml.etree.ElementTree import Element, tostring

from defusedxml.ElementTree import fromstring

#: Fixed numbers of objects that every gvmd brings along.
FULL_AND_FAST = "daba56c8-73ec-11df-a475-002264764cea"
OPENVAS_SCANNER = "08b69003-5fc2-4037-a479-93b440211c73"
ALL_IANA_TCP = "33d0cd82-57c6-11e1-8ed1-406186ea4fc5"
XML_FORMAT = "a994b278-1f62-11e1-96ac-406186ea4fc5"
#: c is Critical, a class that older versions did not have. Without it these results are missing without a message.
EVERYTHING = "apply_overrides=0 levels=chmlg rows=-1 min_qod=0 first=1 sort-reverse=severity"
#: The only names that may be scanned. They exist in the network of the laboratory and nowhere else.
TARGETS = ("metasploitable", "dvwa", "juice-shop")

Transport = Callable[[str], str]


class ScanFailed(RuntimeError):
    pass


def gvm_cli(compose: Sequence[str], user: str, password: str) -> Transport:
    """Sends one command. The password goes through the environment, not on the command line of the host."""

    def send(command: str) -> str:
        inside = 'gvm-cli --gmp-username "$GMP_USER" --gmp-password "$GMP_PASSWORD" socket --xml "$GMP_COMMAND"'
        env = {**os.environ, "GMP_USER": user, "GMP_PASSWORD": password, "GMP_COMMAND": command}
        names = [x for n in ("GMP_USER", "GMP_PASSWORD", "GMP_COMMAND") for x in ("-e", n)]
        r = subprocess.run(
            [*compose, "run", "--rm", "--no-deps", "-T", *names, "gvm-tools", "sh", "-c", inside],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if r.returncode:
            raise ScanFailed(r.stderr.strip()[-500:] or f"gvm-cli ended with {r.returncode}")
        return r.stdout

    return send


class Gmp:
    def __init__(self, send: Transport):
        self.send = send

    def ask(self, command: str) -> Element:
        answer = fromstring(self.send(command))
        status = answer.get("status", "")
        if not status.startswith("2"):
            hint = ". The feeds may still be loading, see `make logs`" if status == "404" else ""
            raise ScanFailed(f"{answer.tag}: {status} {answer.get('status_text')}{hint}")
        return answer

    def create_target(self, host: str) -> str:
        if host not in TARGETS:
            raise ScanFailed(f"{host} is not a target of this laboratory, allowed: {', '.join(TARGETS)}")
        name = f"{host} {time.strftime('%Y-%m-%d %H:%M:%S')}"
        return self.ask(
            f"<create_target><name>{name}</name><hosts>{host}</hosts><alive_tests>Consider Alive</alive_tests>"
            f'<port_list id="{ALL_IANA_TCP}"/></create_target>'
        ).get("id", "")

    def create_task(self, name: str, target: str) -> str:
        return self.ask(
            f'<create_task><name>{name}</name><target id="{target}"/><config id="{FULL_AND_FAST}"/>'
            f'<scanner id="{OPENVAS_SCANNER}"/></create_task>'
        ).get("id", "")

    def start(self, task: str) -> str:
        return self.ask(f'<start_task task_id="{task}"/>').findtext("report_id", "")

    def status(self, task: str) -> tuple[str, int]:
        node = self.ask(f'<get_tasks task_id="{task}"/>').find("task")
        if node is None:
            raise ScanFailed("the task has disappeared")
        return node.findtext("status", ""), int(node.findtext("progress", "0") or 0)

    def report(self, report: str) -> Element:
        return self.ask(
            f'<get_reports report_id="{report}" format_id="{XML_FORMAT}" details="1" ignore_pagination="1" '
            f'filter="{EVERYTHING}"/>'
        )


def run(
    gmp: Gmp,
    host: str,
    out: Path,
    every: float = 60,
    tell: Callable[[str], None] = print,
    sleep: Callable[[float], None] = time.sleep,
) -> Path:
    """The whole scan. On 4 December 2026 it took one hour for Metasploitable2."""
    task = gmp.create_task(f"Laboratory: {host}", gmp.create_target(host))
    report = gmp.start(task)
    while True:
        status, progress = gmp.status(task)
        tell(f"{time.strftime('%H:%M:%S')}  {status}  {max(progress, 0)}%")
        if status == "Done":
            break
        if status in ("Stopped", "Interrupted"):
            raise ScanFailed(f"the scan ended with the status {status}")
        sleep(every)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(tostring(gmp.report(report), encoding="utf-8"))
    return out
