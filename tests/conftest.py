import json
from pathlib import Path

import matplotlib
import pytest

# Draw off-screen, so tests run without a display (CI, servers).
matplotlib.use("Agg")

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def display_values():
    """Stored Display node color/style values. STUB: see the fixture's _source."""
    with open(FIXTURES / "display_values.json") as f:
        return json.load(f)
