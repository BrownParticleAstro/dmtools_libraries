"""Tests for dmtools_libraries.style. Expected values come from issue #4."""
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import pytest

from dmtools_libraries.style import (
    COLOR_CHOICES,
    STYLE_CHOICES,
    is_valid_color,
    is_valid_style,
    load_choices,
    parse_color,
    parse_style,
    trace_kwargs,
)

# ---------------------------------------------------------------------------
# Colours
# ---------------------------------------------------------------------------

# The legacy colour table from issue #4: code -> (colour, alpha).
LEGACY_COLORS = {
    **{c: ("black", 1) for c in ("k", "black", "Blk")},
    **{c: ("red", 1) for c in ("r", "red", "Red", "dkr")},
    **{c: ("green", 1) for c in ("dkg", "DkG", "green", "Grn")},
    **{c: ("green", 0.5) for c in ("ltg", "LtG")},
    **{c: ("red", 0.5) for c in ("ltr", "LtR")},
    "b": ("blue", 1),
    **{c: ("blue", 0.5) for c in ("ltb", "LtB", "Blue", "Blu", "DkB")},
    **{c: ("cyan", 1) for c in ("c", "Cyan", "cyan")},
    **{c: ("grey", 1) for c in ("g", "grey")},
    **{f"g{n}": ("grey", n / 100) for n in range(10, 100, 10)},
    "G60": ("grey", 0.6),
    **{c: ("magenta", 1) for c in ("m", "magenta", "Mag")},
    **{c: ("yellow", 1) for c in ("y", "yellow", "Yel")},
    **{c: ("white", 1) for c in ("w", "white")},
}


@pytest.mark.parametrize("code,expected", sorted(LEGACY_COLORS.items()))
def test_legacy_colors(code, expected):
    color, alpha = expected
    # Where DMTools used alpha 1, no alpha is given, so the style decides.
    assert parse_color(code) == (color, None if alpha == 1 else alpha)
    assert trace_kwargs(code, "line")["plot"]["alpha"] == alpha
    assert is_valid_color(code)


@pytest.mark.parametrize("value,expected", [
    ("tab:orange", ("tab:orange", None)),
    ("cornflowerblue", ("cornflowerblue", None)),
    ("C3", ("C3", None)),
    ("#1f77b4", ("#1f77b4", None)),
    ("#1f77b4cc", ("#1f77b4", 0.8)),     # alpha from the last byte
    ("#1f77b4.3", ("#1f77b4", 0.3)),
    ("r.5", ("red", 0.5)),
    ("red.25", ("red", 0.25)),
    ("tab:orange.75", ("tab:orange", 0.75)),
    # Lowercase "blue" isn't a legacy code ("Blue" is). DMTools drew it black.
    ("blue", ("blue", None)),
])
def test_matplotlib_colors_and_alpha(value, expected):
    assert parse_color(value) == expected
    assert is_valid_color(value)


@pytest.mark.parametrize("value,expected", [
    ("ltg.8", ("green", 0.8)),   # suffix replaces the legacy alpha
    ("g.5", ("grey", 0.5)),
    ("g10.5", ("grey", 0.5)),
])
def test_alpha_suffix_on_legacy_codes(value, expected):
    assert parse_color(value) == expected


@pytest.mark.parametrize("value", [
    None, "", "   ", "notacolour", "0.5", ".5", "1", "#1f77b4cc.3", "none",
    "notacolour.5", 42,
])
def test_invalid_colors_give_black_without_raising(value):
    assert parse_color(value) == ("black", None)
    assert not is_valid_color(value)


def test_legacy_false_uses_matplotlib_meanings():
    assert parse_color("g", legacy=False) == ("g", None)  # matplotlib green
    assert not is_valid_color("ltg", legacy=False)
    assert parse_color("ltg", legacy=False) == ("black", None)


# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("value,name,linestyle", [
    ("line", "line", "-"), ("Line", "line", "-"), ("lines", "line", "-"),
    ("-", "line", "-"), ("solid", "line", "-"),
    ("dash", "dash", "--"), ("Dash", "dash", "--"), ("dashed", "dash", "--"),
    ("--", "dash", "--"),
    ("dotted", "dotted", ":"), ("dot", "dotted", ":"), ("Dot", "dotted", ":"),
    (":", "dotted", ":"),
    ("dashdot", "dashdot", "-."), ("-.", "dashdot", "-."),
])
def test_line_styles(value, name, linestyle):
    assert parse_style(value) == name
    assert is_valid_style(value)
    kw = trace_kwargs("r", value)
    assert kw["kind"] == "line"
    assert kw["plot"]["linestyle"] == linestyle
    assert kw["plot"]["linewidth"] == 1


# The marker table from issue #4: input -> (canonical name, marker, size).
MARKERS = {
    "point": ("point", ".", 8),
    "cross": ("cross", "x", 8), "Cross": ("cross", "x", 8),
    "circle": ("circle", "o", 8),
    "plus": ("plus", "+", 8),
    "asterisk": ("star", "*", 12), "star": ("star", "*", 12),
    "pentagon": ("pentagon", "p", 10), "pent": ("pentagon", "p", 10),
    "hexagon": ("hexagon", "h", 10), "hex": ("hexagon", "h", 10),
    "triangle": ("triangle-up", "^", 10),
    "triu": ("triangle-up", "^", 10), "triangle-up": ("triangle-up", "^", 10),
    "trid": ("triangle-down", "v", 10), "triangle-down": ("triangle-down", "v", 10),
    "tril": ("triangle-left", "<", 10), "triangle-left": ("triangle-left", "<", 10),
    "trir": ("triangle-right", ">", 10), "triangle-right": ("triangle-right", ">", 10),
}


@pytest.mark.parametrize("value,expected", sorted(MARKERS.items()))
def test_marker_styles(value, expected):
    name, marker, size = expected
    assert parse_style(value) == name
    kw = trace_kwargs("r", value)
    assert kw["kind"] == "marker"
    assert kw["plot"]["marker"] == marker
    assert kw["plot"]["markersize"] == size
    assert kw["plot"]["linestyle"] == "None"


@pytest.mark.parametrize("value", [None, "", "zigzag", 3])
def test_unknown_style_is_a_line(value):
    assert parse_style(value) == "line"
    assert not is_valid_style(value)
    assert trace_kwargs("r", value)["plot"]["linestyle"] == "-"


# ---------------------------------------------------------------------------
# Alpha rules
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("color,style,alpha", [
    ("r", "fill", 0.35),          # plain fill = fill-medium
    ("r", "Fill", 0.35),
    ("r", "fill-light", 0.15),
    ("r", "fill-medium", 0.35),
    ("r", "fill-dark", 0.60),
    ("r.7", "fill", 0.7),         # colour alpha wins
    ("r.7", "fill-light", 0.7),
    ("ltg", "fill", 0.5),         # legacy alpha wins
    ("g10", "fill", 0.1),
    ("g90", "fill-dark", 0.9),
    ("#ff000080", "fill", 0.502),
    ("r", "line", 1),
    ("r", "circle", 1),
    ("ltg", "line", 0.5),         # lt* lines are semi-transparent now
    ("g10", "point", 0.1),
    ("r.25", "dash", 0.25),
])
def test_alpha_rules(color, style, alpha):
    kw = trace_kwargs(color, style)
    assert kw["plot"]["alpha"] == pytest.approx(alpha)
    assert kw["fill"]["alpha"] == pytest.approx(alpha)


def test_fill_kind():
    kw = trace_kwargs("ltg", "fill")
    assert kw == {
        "kind": "fill",
        "style": "fill-medium",
        "plot": {"color": "green", "alpha": 0.5, "linestyle": "None",
                 "linewidth": 0, "marker": None, "markersize": 0, "zorder": 0.5},
        "fill": {"color": "green", "alpha": 0.5, "zorder": 0.5},
    }


@pytest.mark.parametrize("style,zorder", [
    ("fill", 0.65), ("fill-light", 0.85), ("fill-medium", 0.65), ("fill-dark", 0.4),
    ("line", 2), ("dash", 2), ("dotted", 2), ("dashdot", 2),
    ("circle", 3), ("point", 3), ("triangle-up", 3),
])
def test_zorder_set_explicitly(style, zorder):
    kw = trace_kwargs("r", style)
    assert kw["plot"]["zorder"] == zorder
    assert kw["fill"]["zorder"] == zorder


@pytest.mark.parametrize("color", ["r", "r.9", "r.01", "#ff0000ff", "g10", "ltg"])
def test_fill_zorder_is_one_minus_alpha_and_below_lines(color):
    for style in ("fill-light", "fill-medium", "fill-dark"):
        kw = trace_kwargs(color, style)
        assert kw["fill"]["zorder"] == pytest.approx(1 - kw["fill"]["alpha"])
        assert kw["fill"]["zorder"] < trace_kwargs(color, "line")["plot"]["zorder"]


def test_darker_fills_sit_beneath_lighter_ones():
    z = {s: trace_kwargs("r", s)["fill"]["zorder"] for s in ("fill-light", "fill-medium", "fill-dark")}
    assert z["fill-dark"] < z["fill-medium"] < z["fill-light"]
    # A colour's own alpha counts too.
    assert trace_kwargs("r.9", "fill-light")["fill"]["zorder"] < trace_kwargs("r.2", "fill-dark")["fill"]["zorder"]


# ---------------------------------------------------------------------------
# Dropdowns, stored values, validation
# ---------------------------------------------------------------------------

def test_dropdown_choices_are_valid_and_canonical():
    for color in COLOR_CHOICES:
        assert is_valid_color(color), color
    for style in STYLE_CHOICES:
        assert is_valid_style(style), style
        assert parse_style(style) == style, "dropdown styles must be canonical"
    assert "dotted" in STYLE_CHOICES and "dot" not in STYLE_CHOICES


def test_dropdown_colors_keep_their_meaning():
    # Each dropdown colour draws that colour and leaves alpha to the style.
    for color in COLOR_CHOICES:
        assert parse_color(color) == (color, None)


def test_load_choices():
    assert load_choices() == {"color": list(COLOR_CHOICES), "style": list(STYLE_CHOICES)}
    with pytest.raises(NotImplementedError):
        load_choices("database")


def test_stored_display_values_are_valid(display_values):
    bad_colors = [c for c in display_values["color"] if not is_valid_color(c)]
    bad_styles = [s for s in display_values["style"] if not is_valid_style(s)]
    assert not bad_colors, f"invalid stored colours: {bad_colors}"
    assert not bad_styles, f"invalid stored styles: {bad_styles}"


# ---------------------------------------------------------------------------
# The kwargs really work with matplotlib
# ---------------------------------------------------------------------------

def test_kwargs_work_with_matplotlib(display_values):
    colors = list(COLOR_CHOICES) + ["ltg", "g50", "#1f77b4cc", "r.5", "notacolour"]
    styles = list(STYLE_CHOICES) + display_values["style"] + ["unknown"]
    fig, ax = plt.subplots()
    try:
        for color in colors:
            for style in styles:
                kw = trace_kwargs(color, style)
                ax.plot([0, 1], [0, 1], **kw["plot"])
                ax.fill([0, 1, 1], [0, 0, 1], **kw["fill"])
                ax.fill_between([0, 1], [0, 1], **kw["fill"])
                mpatches.Patch(**kw["fill"])
        fig.canvas.draw()
    finally:
        plt.close(fig)


# ---------------------------------------------------------------------------
# Marker codes come from matplotlib, like colours
# ---------------------------------------------------------------------------

from matplotlib.lines import Line2D  # noqa: E402

MPL_MARKER_CODES = [code for code, description in Line2D.markers.items()
                    if isinstance(code, str) and description != "nothing"]


@pytest.mark.parametrize("code", MPL_MARKER_CODES)
def test_every_matplotlib_marker_code_is_accepted(code):
    assert is_valid_style(code)
    kw = trace_kwargs("r", code)
    assert kw["kind"] == "marker"
    assert kw["plot"]["marker"] == code


@pytest.mark.parametrize("value,name,marker,size", [
    ("s", "square", "s", 8), ("square", "square", "s", 8), ("Square", "square", "s", 8),
    ("D", "diamond", "D", 8), ("d", "thin-diamond", "d", 8),
    ("X", "x-filled", "X", 8), ("x", "cross", "x", 8),          # case matters for codes
    ("P", "plus-filled", "P", 8), ("p", "pentagon", "p", 10),
    ("H", "hexagon2", "H", 8), ("h", "hexagon", "h", 10),
    ("o", "circle", "o", 8), ("^", "triangle-up", "^", 10),     # named markers keep their size
])
def test_matplotlib_marker_codes_and_names(value, name, marker, size):
    assert parse_style(value) == name
    kw = trace_kwargs("r", value)
    assert (kw["plot"]["marker"], kw["plot"]["markersize"]) == (marker, size)


def test_no_marker_codes_are_not_markers():
    for value in ("None", "none", " "):
        assert parse_style(value) == "line"
        assert not is_valid_style(value)
