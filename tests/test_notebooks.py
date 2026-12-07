"""
Run the example notebooks top to bottom against the local code.

Cells tagged "install" are skipped (the package under test is already
installed), and so are cells tagged "network" or "secrets", so the tests
stay offline.
"""
from pathlib import Path

import pytest

nbformat = pytest.importorskip("nbformat")
nbclient = pytest.importorskip("nbclient")

EXAMPLES = Path(__file__).parent.parent / "examples"
SKIP_TAGS = {"install", "network", "secrets"}


@pytest.mark.parametrize("path", sorted(EXAMPLES.glob("*.ipynb")), ids=lambda p: p.name)
def test_notebook_runs(path, tmp_path):
    nb = nbformat.read(path, as_version=4)
    nb.cells = [c for c in nb.cells if not SKIP_TAGS & set(c.metadata.get("tags", []))]
    client = nbclient.NotebookClient(nb, timeout=120, kernel_name="python3",
                                     resources={"metadata": {"path": str(tmp_path)}})
    client.execute()
