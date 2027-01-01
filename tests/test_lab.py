"""Rules of the laboratory that can be read from its files, without Docker."""

import re
import subprocess

import pytest
import yaml

from gvmreport.scan import TARGETS


@pytest.fixture(scope="module")
def lab(root):
    return yaml.safe_load((root / "lab/compose.yaml").read_text(encoding="utf-8"))


def test_targets_have_no_way_out_and_no_open_port(lab):
    """internal alone leaves the computer that runs Docker an address in the network, isolated takes it away."""
    network = lab["networks"]["lab"]
    assert network["internal"] is True
    assert network["driver_opts"] == {"com.docker.network.bridge.gateway_mode_ipv4": "isolated"}
    assert network["enable_ipv6"] is False
    for name in TARGETS:
        service = lab["services"][name]
        assert service["networks"] == ["lab"]
        assert "ports" not in service
        assert "privileged" not in service


def test_published_ports_are_local(root):
    seen = 0
    for path in (root / "lab").glob("*.yaml"):
        for name, service in yaml.safe_load(path.read_text(encoding="utf-8"))["services"].items():
            for port in service.get("ports", []):
                seen += 1
                assert port.startswith("127.0.0.1:"), (path.name, name, port)
    assert seen == 3


def test_targets_are_the_images_of_december(root, lab):
    """The digests stand in the logs of 4 December, written there by docker pull."""
    logs = "".join(p.read_text(encoding="utf-8", errors="ignore") for p in sorted((root / "logi").glob("faza*")))
    for name in TARGETS:
        digest = lab["services"][name]["image"].split("@")[1]
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", digest)
        assert f"Digest: {digest}" in logs


def test_only_the_scanner_joins_the_targets(root, lab):
    joined = yaml.safe_load((root / "lab/greenbone.yaml").read_text(encoding="utf-8"))
    assert list(joined["services"]) == ["ospd-openvas"]
    assert joined["networks"]["lab"] == {"external": True, "name": lab["networks"]["lab"]["name"]}


def test_no_password_in_the_new_files(root):
    text = (root / "lab/wordpress.yaml").read_text(encoding="utf-8")
    values = re.findall(r"PASSWORD: (.+)", text)
    assert values == ['"yes"', *["${WORDPRESS_DB_PASSWORD:?run lab/lab.sh env first}"] * 2]
    assert "lab/.env" in (root / ".gitignore").read_text(encoding="utf-8")


def test_script_explains_itself(root):
    r = subprocess.run([root / "lab/lab.sh"], capture_output=True, text=True, check=False)
    assert r.returncode == 2
    assert "usage" in r.stderr
