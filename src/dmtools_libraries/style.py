"""
Turn DMTools Display ``color`` and ``style`` strings into matplotlib kwargs.

The main entry point is ``trace_kwargs(color, style)``. It accepts a wide
range of input so that stored Display nodes keep drawing, and never raises:
an unknown colour draws black, an unknown style draws a line. Accepted:
- colours: legacy DMTools codes, and anything matplotlib accepts (CSS names,
  tab:, xkcd:, C0-C9, hex), with an optional alpha suffix ("r.5");
- styles: named lines, fills and markers, matplotlib line style shorthands,
  and every matplotlib marker (Line2D.markers), by code or name.
Colours and markers come from matplotlib itself, not copied lists.

``COLOR_CHOICES`` and ``STYLE_CHOICES`` are the short lists for UI dropdowns.
Every dropdown value is valid input; not every valid input is in a dropdown.

``is_valid_color`` / ``is_valid_style`` apply the same rules as the parser,
for save validation.

Rules and the reasons for them: GitHub issue #4.
"""
import re

from matplotlib.colors import is_color_like, to_hex, to_rgba
from matplotlib.lines import Line2D

# ---------------------------------------------------------------------------
# Dropdown choices
# ---------------------------------------------------------------------------

COLOR_CHOICES = (
    "black", "red", "green", "blue", "cyan", "grey", "magenta", "yellow", "white",
)

STYLE_CHOICES = (
    "line", "dash", "dotted", "dashdot",
    "fill-light", "fill-medium", "fill-dark",
    "point", "cross", "circle", "plus", "star", "pentagon", "hexagon",
    "triangle-up", "triangle-down", "triangle-left", "triangle-right",
)


def load_choices(source=None):
    """
    Return the dropdown choices as {"color": [...], "style": [...]}.

    STUB: the choices may move into the DMTools database (dmtools#87). A
    database or API source would plug in here, selected by ``source``. Until
    then only ``source=None`` (the constants above) is supported. This
    package must not connect to the database or API itself.
    """
    if source is not None:
        raise NotImplementedError("STUB: only source=None is supported")
    return {"color": list(COLOR_CHOICES), "style": list(STYLE_CHOICES)}


# ---------------------------------------------------------------------------
# Colours
# ---------------------------------------------------------------------------

DEFAULT_COLOR = "black"

# Legacy DMTools colour codes -> (colour, alpha). Exact case, as in DMTools.
# Legacy wins over matplotlib: "g" is grey, not green. alpha is None where
# DMTools used 1: only lt* and gNN set an alpha, so that the others leave
# the style's alpha (e.g. a fill's) in place.
_LEGACY_COLORS = {}


def _legacy(codes, color, alpha):
    for code in codes:
        _LEGACY_COLORS[code] = (color, alpha)


_legacy(("k", "black", "Blk"), "black", None)
_legacy(("r", "red", "Red", "dkr"), "red", None)
_legacy(("dkg", "DkG", "green", "Grn"), "green", None)
_legacy(("ltg", "LtG"), "green", 0.5)
_legacy(("ltr", "LtR"), "red", 0.5)
_legacy(("b",), "blue", None)
_legacy(("ltb", "LtB", "Blue", "Blu", "DkB"), "blue", 0.5)
_legacy(("c", "Cyan", "cyan"), "cyan", None)
_legacy(("g", "grey"), "grey", None)
for _n in range(10, 100, 10):
    _legacy((f"g{_n}",), "grey", _n / 100)
_legacy(("G60",), "grey", 0.6)
_legacy(("m", "magenta", "Mag"), "magenta", None)
_legacy(("y", "yellow", "Yel"), "yellow", None)
_legacy(("w", "white"), "white", None)
del _n

# "<base>.<digits>": alpha suffix, e.g. "r.5" -> alpha 0.5, "red.25" -> 0.25.
_ALPHA_SUFFIX = re.compile(r"^(.+?)\.(\d+)$")
_NUMBER = re.compile(r"^\s*[+-]?(\d+\.?\d*|\.\d+)\s*$")
_HEX_WITH_ALPHA = re.compile(r"^#([0-9a-fA-F]{4}|[0-9a-fA-F]{8})$")


def _base_color(base, legacy):
    """Parse a colour without suffix -> (colour, alpha or None), or None if invalid."""
    if legacy and base in _LEGACY_COLORS:
        return _LEGACY_COLORS[base]
    # matplotlib accepts grey levels such as "0.5"; they clash with the
    # alpha suffix, so they're invalid here. "none" would be invisible.
    if _NUMBER.match(base) or base.lower() == "none":
        return None
    if not is_color_like(base):
        return None
    if _HEX_WITH_ALPHA.match(base):
        rgba = to_rgba(base)
        return to_hex(rgba, keep_alpha=False), round(rgba[3], 3)
    return base, None


def _parse_color(value, legacy=True):
    """-> (colour, alpha or None, valid)."""
    if not isinstance(value, str) or not value.strip():
        return DEFAULT_COLOR, None, False
    value = value.strip()

    match = _ALPHA_SUFFIX.match(value)
    if match and not _NUMBER.match(match.group(1)):
        base, digits = match.groups()
        # An alpha suffix can't be combined with an alpha in the hex.
        if _HEX_WITH_ALPHA.match(base):
            return DEFAULT_COLOR, None, False
        parsed = _base_color(base, legacy)
        if parsed is None:
            return DEFAULT_COLOR, None, False
        return parsed[0], float("0." + digits), True

    parsed = _base_color(value, legacy)
    if parsed is None:
        return DEFAULT_COLOR, None, False
    return parsed[0], parsed[1], True


def parse_color(value, legacy=True):
    """
    Parse a Display colour -> (colour, alpha). alpha is None when the input
    doesn't set one. Never raises: invalid input gives ("black", None).

    With legacy=False the legacy DMTools codes aren't recognised and single
    letters have their matplotlib meaning ("g" is green).
    """
    color, alpha, _ = _parse_color(value, legacy)
    return color, alpha


def is_valid_color(value, legacy=True):
    """True if parse_color understands value (rather than falling back to black)."""
    return _parse_color(value, legacy)[2]


# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------

DEFAULT_STYLE = "line"

# canonical name -> (kind, settings)
_LINES = {
    "line": "-",
    "dash": "--",
    "dotted": ":",
    "dashdot": "-.",
}
_FILL_ALPHAS = {
    "fill-light": 0.15,
    "fill-medium": 0.35,
    "fill-dark": 0.60,
}
_MARKERS = {
    "point": (".", 8),
    "cross": ("x", 8),
    "circle": ("o", 8),
    "plus": ("+", 8),
    "star": ("*", 12),
    "pentagon": ("p", 10),
    "hexagon": ("h", 10),
    "triangle-up": ("^", 10),
    "triangle-down": ("v", 10),
    "triangle-left": ("<", 10),
    "triangle-right": (">", 10),
}

# Accepted input -> canonical name. Matched case-insensitively.
_STYLE_ALIASES = {name: name for name in (*_LINES, *_FILL_ALPHAS, *_MARKERS)}
_STYLE_ALIASES.update({
    "-": "line", "lines": "line", "solid": "line",
    "--": "dash", "dashed": "dash",
    ":": "dotted", "dot": "dotted",
    "-.": "dashdot",
    "fill": "fill-medium",
    "asterisk": "star",
    "pent": "pentagon",
    "hex": "hexagon",
    "triangle": "triangle-up", "triu": "triangle-up",
    "trid": "triangle-down",
    "tril": "triangle-left",
    "trir": "triangle-right",
})

# Every other marker matplotlib offers, taken from matplotlib itself (like
# colours), not a copied list: e.g. "s" -> "square", "D" -> "diamond".
# Codes are case-sensitive ("D" diamond, "d" thin diamond), so they're
# matched exactly; their names ("square", "thin-diamond") are matched
# case-insensitively like other styles. Codes that are one of the named
# markers above ("o", "x", "^"...) map to that name and keep its size.
MPL_MARKER_SIZE = 8
_MARKER_CODES = {}  # exact code -> canonical name
_NAMED_BY_SYMBOL = {symbol: name for name, (symbol, _) in _MARKERS.items()}
for _code, _description in Line2D.markers.items():
    if not isinstance(_code, str) or _description == "nothing":
        continue  # integer tick/caret codes, and the "no marker" codes
    if _code in _NAMED_BY_SYMBOL:
        _MARKER_CODES[_code] = _NAMED_BY_SYMBOL[_code]
        continue
    _name = _description.replace("_", "-")
    _MARKERS[_name] = (_code, MPL_MARKER_SIZE)
    _MARKER_CODES[_code] = _name
    _STYLE_ALIASES[_name] = _name
del _code, _description, _name


def _parse_style(value):
    """-> (canonical name, valid)."""
    if not isinstance(value, str):
        return DEFAULT_STYLE, False
    value = value.strip()
    name = _MARKER_CODES.get(value) or _STYLE_ALIASES.get(value.lower())
    if name is None:
        return DEFAULT_STYLE, False
    return name, True


def parse_style(value):
    """
    Parse a Display style -> canonical name, e.g. "--" -> "dash",
    "Dot" -> "dotted", "fill" -> "fill-medium". Unknown input gives "line".
    """
    return _parse_style(value)[0]


def is_valid_style(value):
    """True if parse_style understands value (rather than falling back to line)."""
    return _parse_style(value)[1]


# ---------------------------------------------------------------------------
# matplotlib kwargs
# ---------------------------------------------------------------------------

# Layering is set explicitly on every artist, never by drawing order: fills
# sit beneath lines, lines beneath markers, whatever order displays arrive
# in. Artists with the same zorder are drawn in the order they're added.
#
# Within the fill layer, darker fills sit beneath lighter ones: a fill's
# zorder is ZORDER["fill"] - alpha (1 - alpha), so fill-dark (0.60) is at
# 0.40, fill-medium (0.35) at 0.65 and fill-light (0.15) at 0.85, all below
# lines. A light fill over a dark one stays visible; the other way round,
# the dark fill would hide it. (From issue #2.)
ZORDER = {"fill": 1, "line": 2, "marker": 3}


def _zorder(kind, alpha):
    if kind == "fill":
        return round(ZORDER["fill"] - alpha, 6)
    return ZORDER[kind]


def trace_kwargs(color, style, legacy=True):
    """
    matplotlib kwargs for a Display's colour and style. Never raises.

    Returns {"kind": "line" | "marker" | "fill", "style": canonical name,
             "plot": {...}, "fill": {...}}:
    - "plot" can be passed straight to ax.plot(**...);
    - "fill" (colour, alpha, zorder) to ax.fill / ax.fill_between / a legend Patch.
    Both carry an explicit zorder: lines 2, markers 3, fills 1 - alpha. So
    fills always draw beneath lines and markers, and darker fills beneath
    lighter ones.

    Alpha: an alpha given in the colour (suffix, #rrggbbaa, legacy lt*/gNN)
    wins. Otherwise fills use their style's alpha (light 0.15, medium 0.35,
    dark 0.60) and everything else 1.
    """
    color_name, color_alpha = parse_color(color, legacy=legacy)
    style_name = parse_style(style)

    if style_name in _FILL_ALPHAS:
        kind = "fill"
        alpha = color_alpha if color_alpha is not None else _FILL_ALPHAS[style_name]
        plot = {"linestyle": "None", "linewidth": 0, "marker": None, "markersize": 0}
    elif style_name in _MARKERS:
        kind = "marker"
        alpha = color_alpha if color_alpha is not None else 1
        marker, size = _MARKERS[style_name]
        plot = {"linestyle": "None", "linewidth": 1, "marker": marker, "markersize": size}
    else:
        kind = "line"
        alpha = color_alpha if color_alpha is not None else 1
        plot = {"linestyle": _LINES[style_name], "linewidth": 1, "marker": None, "markersize": 0}

    return {
        "kind": kind,
        "style": style_name,
        "plot": {"color": color_name, "alpha": alpha, **plot, "zorder": _zorder(kind, alpha)},
        "fill": {"color": color_name, "alpha": alpha, "zorder": _zorder(kind, alpha)},
    }
