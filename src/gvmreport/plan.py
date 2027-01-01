"""Findings to repairs: which piece of work closes which findings, and what to do first.

The numbers are a calculation from the list of one scan.
Only a second scan shows whether a repair worked: `gvmreport diff`.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

from gvmreport.model import DEFAULT_QOD, Finding


@dataclass(frozen=True)
class Repair:
    id: str
    title: str
    steps: str
    matches: Callable[[Finding], bool]


@dataclass
class Item:
    """A repair together with the findings that it closes."""

    repair: Repair
    findings: list[Finding] = field(default_factory=list)

    @property
    def sure(self) -> int:
        return sum(f.qod >= DEFAULT_QOD for f in self.findings)

    @property
    def worst(self) -> float:
        return max((f.severity for f in self.findings), default=0.0)

    @property
    def worst_sure(self) -> float:
        return max((f.severity for f in self.findings if f.qod >= DEFAULT_QOD), default=0.0)


def _name(pattern: str) -> Callable[[Finding], bool]:
    rx = re.compile(pattern, re.IGNORECASE)
    return lambda f: rx.search(f.name) is not None


def _port(*numbers: int) -> Callable[[Finding], bool]:
    return lambda f: f.port_number in numbers


#: The first repair that matches takes the finding, so the special ones stand before the general ones.
REPAIRS = (
    Repair(
        "legacy-login",
        "Switch off rlogin, rsh and telnet",
        "Remove the services from inetd, delete .rhosts and hosts.equiv, log in with SSH keys",
        _port(23, 512, 513, 514),
    ),
    Repair(
        "irc",
        "Remove the IRC server",
        "Version 3.2.8.1 had a back door on some mirrors from November 2009 to June 2010: uninstall it, "
        "install a signed current one only if it is needed",
        _name(r"unrealircd"),
    ),
    Repair(
        "tls",
        "New TLS configuration and certificate",
        "TLS 1.2 or newer, no export and CBC suites, no renegotiation by the "
        "client, key of 2048 bits or more, SHA-256, for Postfix and PostgreSQL",
        _name(r"^SSL/TLS|STARTTLS|SSL/TLS, D\(HE\)ater"),
    ),
    Repair(
        "webapps",
        "Remove web applications nobody uses",
        "Delete phpMyAdmin, TWiki, awiki, QWikiwiki, phpinfo pages and old "
        "copies of jQuery, keep what remains behind a login",
        _name(
            r"phpmyadmin|twiki|awiki|qwikiwiki|jquery|phpinfo|easyphp|"
            r"cleartext transmission.*http"
        ),
    ),
    Repair("php", "Update PHP", "A branch that still gets security updates, cgi mode off", _name(r"^PHP\b")),
    Repair(
        "apache",
        "Update and harden Apache",
        "Current 2.4, TRACE off, PUT and DELETE off, no directory listing, no /doc",
        lambda f: _name(r"apache|http|directory|/doc")(f) or f.port_number in (80, 443, 8080, 8180),
    ),
    Repair(
        "samba",
        "Update Samba",
        "A supported version, SMB1 off, no username map script, port 445 only for the machines that need it",
        _name(r"samba|\bsmb"),
    ),
    Repair(
        "postgresql",
        "Update PostgreSQL",
        "A supported version, a new password for postgres, listen_addresses and pg_hba.conf "
        "limited to the application",
        _name(r"postgresql"),
    ),
    Repair(
        "ssh",
        "Update and harden OpenSSH",
        "A supported version, no 1024-bit groups, no CBC, no MD5, no ssh-dss, keys instead of passwords",
        _name(r"openssh|\(ssh|openbsd"),
    ),
    Repair(
        "ftp",
        "Remove FTP or replace it with SFTP",
        "No anonymous login, new passwords, vsftpd and ProFTPD uninstalled when SFTP is enough",
        _name(r"ftp"),
    ),
    Repair(
        "smtp",
        "Harden Postfix",
        "disable_vrfy_command = yes, listen on localhost unless it is a mail server",
        _port(25),
    ),
    Repair(
        "network",
        "Network settings of the kernel",
        "tcp_timestamps = 0 and no answer to ICMP timestamp requests, low priority",
        _name(r"timestamp"),
    ),
)
OTHER = Repair("other", "Look at it one by one", "No rule fits, read the solution in the report", lambda f: True)


def assign(finding: Finding) -> Repair:
    return next((r for r in REPAIRS if r.matches(finding)), OTHER)


def plan(findings: Iterable[Finding]) -> list[Item]:
    """Repairs in the order of work: first what closes sure findings of the highest class, then by their number."""
    items: dict[str, Item] = {}
    for f in findings:
        if f.severity <= 0:
            continue
        repair = assign(f)
        items.setdefault(repair.id, Item(repair)).findings.append(f)
    return sorted(items.values(), key=lambda i: (-(i.worst_sure >= 7), -i.sure, -len(i.findings), i.repair.id))
