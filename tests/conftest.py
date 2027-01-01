from pathlib import Path

import pytest

from gvmreport.parse import load

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def root():
    return ROOT


@pytest.fixture(scope="session")
def full():
    """Export of 4 December 2026 with levels=hmlg and min_qod=0."""
    return load(ROOT / "logi/faza13_report_full.xml")


@pytest.fixture(scope="session")
def short():
    """Export of the same scan with levels=hml and min_qod=70."""
    return load(ROOT / "logi/faza13_report.xml")
