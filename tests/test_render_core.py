"""
render_plot_core / render_legend_core with the style module (issue #4) and
fill layering (issue #1): fills beneath lines and markers via an explicit
zorder, not by drawing order.
"""
import asyncio

import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.collections import PolyCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon

from dmtools_libraries.render_core import render_legend_core, render_plot_core

PLOT_PROPERTIES = {
    "name": "test",
    "plotType": "Cross Section vs WIMP Mass",
    "xUnits": "GeV/c^2",
    "xMin": 1,
    "xMax": 1000,
    "yMin": -43,
    "yMax": -37,
}


def display(color, style, traces, display_id=1):
    return {
        "record": {"id": display_id},
        "properties": {"color": color, "style": style},
        "data": [{
            "record": {"id": display_id * 10},
            "properties": {
                "dataLabelShort": f"{color} {style}",
                "xUnits": "GeV/c^2",
                "xRescale": 1,
                "yRescale": 1,
                "values": traces,
            },
        }],
    }


# A horizontal line at 1e-40, and a band from 1e-41 to 1e-39 covering it.
LINE = [[[2, 1e-40], [500, 1e-40]]]
BAND = [
    [[2, 1e-39], [500, 1e-39]],
    [[2, 1e-41], [500, 1e-41]],
]
SINGLE = [[[2, 1e-39], [500, 1e-39]]]


def render(displays):
    _, fig = asyncio.run(render_plot_core(
        plot_data={"plot_node": {"record": {"id": 1}}},
        plot_properties=PLOT_PROPERTIES,
        display_data_list=displays,
        output_format="object",
    ))
    return fig


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def visible_lines(ax):
    return [a for a in ax.lines if a.get_linewidth() > 0 or a.get_marker() not in (None, "None", "")]


def fills(ax):
    return [a for a in ax.patches if isinstance(a, Polygon)] + \
           [a for a in ax.collections if isinstance(a, PolyCollection)]


@pytest.mark.parametrize("order", ["line first", "fill first"])
def test_fills_draw_beneath_lines(order):
    line = display("blue", "line", LINE, 1)
    band = display("red", "fill-dark", BAND, 2)
    fig = render([line, band] if order == "line first" else [band, line])
    ax = fig.axes[0]

    # Explicit zorder, whatever the display order.
    assert fills(ax) and visible_lines(ax)
    assert max(f.get_zorder() for f in fills(ax)) < min(l.get_zorder() for l in visible_lines(ax))

    # And in the pixels: where the line crosses the band, the line's blue
    # shows, not the band's red on top of it.
    fig.canvas.draw()
    pixels = np.asarray(fig.canvas.buffer_rgba())
    height = pixels.shape[0]
    blue_minus_red = []
    for x in (5, 20, 100):
        px, py = ax.transData.transform((x, 1e-40))
        row, col = int(round(height - py)), int(round(px))
        window = pixels[row - 1:row + 2, col].astype(int)
        blue_minus_red.append(max(p[2] - p[0] for p in window))
    assert all(d > 100 for d in blue_minus_red), blue_minus_red


def test_darker_fills_draw_beneath_lighter_ones():
    # Overlapping dark and light fills, listed in both orders: zorder
    # (1 - alpha), not drawing order, decides, so the images are identical.
    dark = display("blue", "fill-dark", BAND, 1)
    light = display("red", "fill-light", [
        [[5, 1e-38], [300, 1e-38]],
        [[5, 1e-40], [300, 1e-40]],
    ], 2)
    images = []
    for order in ([dark, light], [light, dark]):
        fig = render(order)
        ax = fig.axes[0]
        polygons = [p for p in ax.patches if isinstance(p, Polygon)]
        by_alpha = {round(p.get_alpha(), 2): p.get_zorder() for p in polygons}
        assert by_alpha[0.6] < by_alpha[0.15] < 2
        fig.canvas.draw()
        images.append(np.asarray(fig.canvas.buffer_rgba()).copy())
    assert np.array_equal(images[0], images[1])


def test_markers_draw_above_lines():
    fig = render([display("blue", "circle", LINE, 1), display("red", "line", LINE, 2)])
    ax = fig.axes[0]
    marker, line = visible_lines(ax)
    assert marker.get_zorder() > line.get_zorder()


@pytest.mark.parametrize("style,alpha", [
    ("fill", 0.35), ("Fill", 0.35), ("fill-light", 0.15),
    ("fill-medium", 0.35), ("fill-dark", 0.60),
])
def test_two_trace_fill_is_one_polygon_with_style_alpha(style, alpha):
    ax = render([display("red", style, BAND)]).axes[0]
    polygons = [p for p in ax.patches if isinstance(p, Polygon)]
    assert len(polygons) == 1
    assert polygons[0].get_alpha() == pytest.approx(alpha)
    assert not [c for c in ax.collections if isinstance(c, PolyCollection)]


def test_single_trace_fill_uses_fill_between():
    ax = render([display("ltg", "fill", SINGLE)]).axes[0]
    collections = [c for c in ax.collections if isinstance(c, PolyCollection)]
    assert len(collections) == 1
    assert collections[0].get_alpha() == pytest.approx(0.5)  # legacy alpha wins
    assert not [p for p in ax.patches if isinstance(p, Polygon)]


def test_object_output_is_closed_but_drawable():
    fig = render([display("red", "line", LINE)])
    assert fig.number not in plt.get_fignums()  # notebooks won't show it twice
    fig.canvas.draw()


def test_lines_are_not_filled():
    ax = render([display("red", "dash", LINE)]).axes[0]
    assert not fills(ax)
    (line,) = visible_lines(ax)
    assert line.get_linestyle() == "--"


def test_legacy_and_unknown_values_render():
    # The old canonical helpers raised on these.
    ax = render([
        display("ltg", "Dot", LINE, 1),
        display("g50", "triangle", LINE, 2),
        display("notacolour", "zigzag", LINE, 3),
    ]).axes[0]
    assert len(visible_lines(ax)) == 3


@pytest.mark.parametrize("properties,expected", [
    ({"dataLabelShort": "New key"}, "New key"),                        # development_ag
    ({"label_short": "Old key"}, "Old key"),                           # production / live API
    ({"dataLabelShort": "New key", "label_short": "Old key"}, "New key"),
    ({"dataLabelShort": "", "label_short": "Old key"}, "Old key"),     # blank counts as missing
    ({}, ""),
])
def test_legend_label_reads_both_keys(properties, expected):
    d = display("red", "line", LINE, 7)
    del d["data"][0]["properties"]["dataLabelShort"]
    d["data"][0]["properties"].update(properties)
    fig = asyncio.run(render_legend_core([d], output_type="notebook"))
    (text,) = fig.axes[0].get_legend().get_texts()
    assert text.get_text() == f"(70):{expected}"


def test_legend_handles_match_kinds():
    fig = asyncio.run(render_legend_core(
        [display("red", "fill-light", BAND, 1), display("blue", "line", LINE, 2),
         display("green", "circle", LINE, 3)],
        output_type="notebook",
    ))
    handles = fig.axes[0].get_legend().legend_handles
    assert isinstance(handles[0], Patch)
    assert handles[0].get_alpha() == pytest.approx(0.15)
    assert handles[0].get_linewidth() == 0
    assert isinstance(handles[1], Line2D) and handles[1].get_linestyle() == "-"
    assert isinstance(handles[2], Line2D) and handles[2].get_marker() == "o"


def test_render_plot_contains_expected_curve():
    # From issue #2 (William Augustyn's plot smoke test): a single curve is
    # drawn once, at the input values, in its colour, on log axes. The
    # display has no record or label, as minimal input should still render.
    masses = [1, 10, 100]
    cross_sections = [3e-44, 5e-44, 4e-44]
    displays = [{
        "properties": {"style": "line", "color": "black"},
        "data": [{"properties": {"xUnits": "GeV/c^2",
                                 "values": [list(zip(masses, cross_sections))]}}],
    }]
    _, fig = asyncio.run(render_plot_core(
        plot_data={},
        plot_properties={"xMin": 1, "xMax": 100, "yMin": -45, "yMax": -42},
        display_data_list=displays,
        output_format="object",
    ))
    fig.canvas.draw()
    assert len(fig.axes) == 1
    ax = fig.axes[0]
    assert len(ax.lines) == 1
    (curve,) = ax.lines
    np.testing.assert_allclose(curve.get_xdata(), masses)
    np.testing.assert_allclose(curve.get_ydata(), cross_sections, atol=0)
    assert curve.get_color() == "black"
    assert ax.get_xscale() == "log" and ax.get_yscale() == "log"
