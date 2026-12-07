"""
Image test: every legacy colour code, drawn as a line, markers and a fill,
compared with a stored reference image.

The reference was made with the matplotlib version DMTools pins (the `test`
extra), so the test is skipped with any other version. To regenerate it after
an intended change, run with DMTOOLS_UPDATE_BASELINE=1 and look at the new
image before committing it.
"""
import os
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pytest
from matplotlib.testing.compare import compare_images

from dmtools_libraries.style import trace_kwargs
from test_style import LEGACY_COLORS

MATPLOTLIB_VERSION = "3.10.1"
BASELINE = Path(__file__).parent / "baseline" / "legacy_colors.png"

# Lowercase "blue" too: DMTools drew it black, now it's blue.
CODES = list(LEGACY_COLORS) + ["blue"]


def draw_legacy_colors(path):
    with matplotlib.rc_context(matplotlib.rcParamsDefault):
        fig, ax = plt.subplots(figsize=(4, 9), dpi=60)
        ax.set_facecolor("#d0d0d0")  # so white and light colours show
        for row, code in enumerate(CODES):
            y = -row
            line = trace_kwargs(code, "line")
            ax.plot([0, 1], [y, y], **line["plot"])
            marker = trace_kwargs(code, "circle")
            ax.plot([1.4, 1.8], [y, y], **marker["plot"])
            fill = trace_kwargs(code, "fill")
            ax.fill([2.2, 3.2, 3.2, 2.2], [y - 0.35, y - 0.35, y + 0.35, y + 0.35],
                    **fill["fill"])
        ax.set_xlim(-0.2, 3.4)
        ax.set_ylim(-len(CODES), 1)
        # No text, so fonts can't change the image.
        ax.set_xticks([])
        ax.set_yticks([])
        fig.savefig(path)
        plt.close(fig)


@pytest.mark.skipif(matplotlib.__version__ != MATPLOTLIB_VERSION,
                    reason=f"reference image made with matplotlib {MATPLOTLIB_VERSION}")
def test_legacy_colors_image(tmp_path):
    actual = tmp_path / "legacy_colors.png"
    draw_legacy_colors(actual)
    if os.environ.get("DMTOOLS_UPDATE_BASELINE") == "1":
        BASELINE.parent.mkdir(exist_ok=True)
        BASELINE.write_bytes(actual.read_bytes())
        pytest.skip(f"reference image updated: {BASELINE}")
    result = compare_images(str(BASELINE), str(actual), tol=2)
    assert result is None, result
