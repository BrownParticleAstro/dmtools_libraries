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


# ---------------------------------------------------------------------------
# Live DMTools API tests (tests/test_api_live.py), from issue #2.
#
# Skipped unless switched on, so the default run stays offline:
#   DMTOOLS_LIVE_TESTS=1     read-only calls to the live server
#   DMTOOLS_ALLOW_WRITES=1   also create/update/delete/archive test records
#                            (changes live data; there's no test server)
# Credentials: DMTOOLS_EMAIL, DMTOOLS_API_KEY. Record to read:
# DMTOOLS_TEST_RECORD_ID (default 19173).
# ---------------------------------------------------------------------------

import os  # noqa: E402
from uuid import uuid4  # noqa: E402


@pytest.fixture(scope="session")
def live():
    if os.environ.get("DMTOOLS_LIVE_TESTS") != "1":
        pytest.skip("live API test: set DMTOOLS_LIVE_TESTS=1 to run")


@pytest.fixture(scope="session")
def anonymous_client(live):
    """A client with placeholder credentials, for calls that need no login."""
    from dmtools_libraries import APIClient
    return APIClient("anyone@example.com", "no-key-needed")


@pytest.fixture(scope="session")
def client(live):
    email = os.environ.get("DMTOOLS_EMAIL")
    api_key = os.environ.get("DMTOOLS_API_KEY")
    if not (email and api_key):
        pytest.skip("live API test: set DMTOOLS_EMAIL and DMTOOLS_API_KEY")
    from dmtools_libraries import APIClient
    return APIClient(dmtools_email_in=email, dmtools_apikey_in=api_key)


@pytest.fixture(scope="session")
def test_record_id():
    return os.environ.get("DMTOOLS_TEST_RECORD_ID", "19173")


@pytest.fixture
def writable_client(client):
    if os.environ.get("DMTOOLS_ALLOW_WRITES") != "1":
        pytest.skip("writes to live DMTools: set DMTOOLS_ALLOW_WRITES=1 to run")
    return client


@pytest.fixture
def data():
    """A disposable Data record. The label is unique so leftovers are easy to find."""
    label = f"API TEST {uuid4().hex[:8]}"
    return {
        'comment': 'TEST DATA FOR API',
        'dateAnnouncement': '2026-11-19',
        'reference': 'WA',
        'year': 2026,
        'defaultColor': 'blue',
        'defaultStyle': 'line',
        'experiment': 'Theory',
        'label': label,
        'label_short': label,   # production key; development_ag renamed it dataLabelShort
        'measurementType': 'Dir',
        'official': 0,
        'greatestHit': 0,
        'open': 0,
        'public': 0,
        'resultType': 'Exp',
        'spinDependency': 'SI',
        'raw': '{[0 1; 0 1; 0 1; 0 1}',
        'values': [[['1, 0'], ['1, 0'], ['1, 0'], ['1, 0']]],
        'xRescale': '1',
        'xUnits': 'GeV',
        'yRescale': '1',
        'yUnits': 'cm^2',
    }
