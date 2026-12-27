"""Open ports: the list of nmap (screen output or -oX) against the ports for which the scanner reports something."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from defusedxml.ElementTree import fromstring

from gvmreport.model import Scan

LINE = re.compile(r"^(\d+)/(tcp|udp)[ \t]+open[ \t]+(\S+)(?:[ \t]+(\S.*?))?[ \t]*$", re.MULTILINE)


@dataclass(frozen=True)
class Service:
    port: int
    protocol: str
    name: str
    version: str = ""


def read_nmap(path: str | Path) -> list[Service]:
    text = Path(path).read_text(encoding="utf-8")
    if "<nmaprun" not in text[:2000]:
        return [Service(int(p), proto, name.rstrip("?"), version) for p, proto, name, version in LINE.findall(text)]
    out = []
    # nmap writes a DOCTYPE without entities of its own, therefore only entities are forbidden here
    for port in fromstring(text, forbid_dtd=False).iter("port"):
        state, service = port.find("state"), port.find("service")
        if state is None or state.get("state") != "open":
            continue
        known = dict(service.items()) if service is not None else {}
        version = " ".join(filter(None, (known.get("product"), known.get("version"))))
        out.append(Service(int(port.get("portid", 0)), port.get("protocol", "tcp"), known.get("name", ""), version))
    return out


def scanner_ports(scan: Scan) -> set[int]:
    return {f.port_number for f in scan.findings if f.port_number}


def compare_ports(services: list[Service], scan: Scan) -> tuple[list[int], list[int], list[int]]:
    """Ports in both lists, only in nmap, only in the scanner."""
    a, b = {s.port for s in services}, scanner_ports(scan)
    return sorted(a & b), sorted(a - b), sorted(b - a)
