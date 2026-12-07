# dmtools_libraries

A pip-installable Python library for drawing dark matter limit plots that look the same everywhere: in [DMTools](https://app.dmtools.brown.edu), and in your own notebooks.

DMTools stores each plot as Displays. Each Display has a `color`, a `style` and one or more data traces (WIMP mass vs cross section). This library holds the code that turns those into matplotlib figures, so DMTools and researchers working in Colab use one implementation. It provides:

- **Colours and styles** (`style.py`): turns a Display's `color` and `style` strings into matplotlib settings, checks values before saving, and lists the dropdown choices.
- **Plot and legend rendering** (`render_core.py`): draws a full DMTools plot and its legend from data you pass in.
- **API client** (`client.py`): reads from and writes to the DMTools external API.
- **Helpers**: mass unit conversion, axis labels, and an HTML table of the API's node schema.

## Install

The library is installed from GitHub for now; it will be published to PyPI later. It needs Python 3.10 or later.

In Colab or Jupyter:

```python
%pip install "git+https://github.com/BrownParticleAstro/dmtools_libraries.git"
```

In a terminal:

```bash
pip install "git+https://github.com/BrownParticleAstro/dmtools_libraries.git"
```

To get a fixed version, add a release tag, for example `...dmtools_libraries.git@v0.3.0`. DMTools pins a tag this way.

## Quick start

```python
import matplotlib.pyplot as plt
from dmtools_libraries import trace_kwargs

fig, ax = plt.subplots()

line = trace_kwargs("red", "dash")          # Display color and style
ax.plot([1, 10, 100], [3, 1, 2], **line["plot"])

band = trace_kwargs("blue", "fill-light")
ax.fill_between([1, 10, 100], [1, 0.5, 1], [4, 2, 3], **band["fill"])
```

`trace_kwargs(color, style)` returns:

- `kind`: `"line"`, `"marker"` or `"fill"`;
- `style`: the canonical style name;
- `plot`: settings to pass straight to `ax.plot(**...)`;
- `fill`: settings to pass straight to `ax.fill(**...)`, `ax.fill_between(**...)` or a legend patch.

It never raises an error: an unknown colour draws black and an unknown style draws a line, so a plot always renders.

## Example notebooks

Each notebook has an "Open in Colab" badge and installs the library itself. Only the last cell of `03` needs a DMTools login.

| Notebook | Shows |
|---|---|
| [`01_colours_and_styles`](https://github.com/BrownParticleAstro/dmtools_libraries/blob/main/examples/01_colours_and_styles.ipynb) | Every accepted colour and style, the dropdown lists, transparency, layering, validation, and what changes compared with DMTools today |
| [`02_render_a_plot`](https://github.com/BrownParticleAstro/dmtools_libraries/blob/main/examples/02_render_a_plot.ipynb) | Drawing a complete plot and legend with `render_plot_core` and `render_legend_core` |
| [`03_dmtools_api`](https://github.com/BrownParticleAstro/dmtools_libraries/blob/main/examples/03_dmtools_api.ipynb) | The API client: schema table, error handling, logging, reading your own data |

## Colours and styles

### Colours

A Display's `color` can be any of these:

- **Any colour matplotlib accepts:** CSS names (`cornflowerblue`), `tab:` names (`tab:orange`), `xkcd:` names, `C0` to `C9`, and hex (`#1f77b4`, or `#1f77b480` with transparency). This list comes from matplotlib itself, not a copy.
- **Legacy DMTools codes**, so existing plots keep drawing:
  - single letters: `k`, `r`, `b`, `c`, `m`, `y`, `w`, and `g`, which is **grey** (not matplotlib's green);
  - spelled-out names: `Blk`, `Red`, `dkr`, `Grn`, `dkg`, `Mag`, `Yel` and similar;
  - half-transparent: `ltg`, `ltr`, `ltb` and `Blue`;
  - grey at 10% to 90%: `g10` to `g90`.
- **A transparency suffix** on any of the above: `.` and digits, so `r.5` is red at 0.5 and `tab:orange.25` is orange at 0.25.

Colour codes are case-sensitive, because legacy `Blue` (half-transparent) and `blue` (opaque) differ.

### Styles

- **Lines:** `line` (`-`), `dash` (`--`, `dashed`), `dotted` (`:`, `dot`), `dashdot` (`-.`).
- **Fills:** `fill-light`, `fill-medium`, `fill-dark`; plain `fill` is the same as `fill-medium`.
- **Markers:** the DMTools names (`point`, `cross`, `circle`, `plus`, `star`, `pentagon`, `hexagon`, `triangle-up`/`down`/`left`/`right`), plus every marker matplotlib offers, by code or name (`s`/`square`, `D`/`diamond`). Marker codes are case-sensitive, as in matplotlib.

Style names ignore case, so `DASHED` works.

### Dropdown lists

`COLOR_CHOICES` and `STYLE_CHOICES` are the short lists for the DMTools UI: nine colour names, plus the lines, fills and named markers. Every dropdown value is valid input, but most valid inputs aren't in the dropdowns.

### Transparency

1. Transparency given in the colour wins: a suffix, `#rrggbbaa`, or the legacy `lt*` and `gNN` codes.
2. Otherwise the style decides: `fill-light` 0.15, `fill-medium` 0.35, `fill-dark` 0.60, and everything else 1.

### Layering

Every trace gets an explicit `zorder`: lines 2, markers 3, and fills `1 - alpha`. So fills always sit beneath lines and markers, and darker fills sit beneath lighter ones (`fill-dark` 0.40, `fill-medium` 0.65, `fill-light` 0.85), whatever order the Displays are drawn in.

### Checking values before saving

`is_valid_color(value)` and `is_valid_style(value)` apply the same rules as the drawing code. `parse_color` and `parse_style` return the parsed values. An invalid value still draws (black, or a plain line), but shouldn't be saved.

```python
from dmtools_libraries import parse_color, parse_style, is_valid_color

parse_color("ltg")        # ('green', 0.5)
parse_color("tab:orange") # ('tab:orange', None)   None: the style decides
parse_style("--")         # 'dash'
is_valid_color("0.5")     # False
```

## Rendering a plot

`render_plot_core` and `render_legend_core` draw from data you pass in; they never fetch it. The web app and notebooks call the same code. Both are `async`; in a notebook use `await`:

```python
from dmtools_libraries.render_core import render_plot_core, render_legend_core

name, fig = await render_plot_core(plot_data, plot_properties, displays, output_format="object")
legend = await render_legend_core(displays, output_type="notebook")
```

`output_format="object"` returns the matplotlib figure, for notebooks. `"base64"` returns SVG and PDF encoded as text, for the web app. Legend labels come from each Data node's `dataLabelShort`, or the older `label_short` used by the live DMTools API. The data layout is shown in [`02_render_a_plot`](https://github.com/BrownParticleAstro/dmtools_libraries/blob/main/examples/02_render_a_plot.ipynb).

## The DMTools API client

```python
from dmtools_libraries import APIClient, display_schema

client = APIClient(email, api_key)            # your DMTools email and API key
node = client.read(id=19173)                  # a list of matching nodes
display_schema(client, node_type="Data")      # the node schema as a table (no login needed)
```

- **Credentials:** in Colab, keep your email and API key in Colab secrets (`DM_TOOLS_EMAIL`, `DM_TOOLS`), never in the notebook.
- **Errors come back as values:** methods return a dict with `"success": False` and an `"error"` message instead of raising, so check the result before using it.
- **Logging:** quiet by default; only warnings and errors are shown. Pass `log_level="INFO"` to see each request and response, or `suppress_logs=True` for errors only. The level applies to every client in the session.
- **Certificates are verified.** The DMTools server doesn't send its full certificate chain, so the library bundles the missing SSL.com intermediate certificate ([issue #5](https://github.com/BrownParticleAstro/dmtools_libraries/issues/5)).
- **`create`, `update`, `delete` and `archive` change live data.** There's no test server.

## Helpers

```python
from dmtools_libraries import convert_mass_units, get_x_label

convert_mass_units(1.0, "GeV", "MeV")   # 1000.0; eV, keV, MeV, GeV, TeV (with or without /c^2)
get_x_label("GeV/c^2")                  # the matplotlib axis label for that unit
```

## Versions and compatibility

- **Python 3.10 or later.** DMTools pins `matplotlib==3.10.1`, which needs 3.10.
- The library works with any matplotlib DMTools can use; the tests pin 3.10.1 so they match what DMTools draws.
- **Releases are git tags** (`v0.2.0`, `v0.3.0`, …). Pin one for reproducible results.

## Development

```bash
pip install -e ".[test]"
MPLBACKEND=Agg python -m pytest
```

The default run is offline. It includes:
- a reference image of every legacy colour;
- the example notebooks, with the cells that install, call the API or need secrets skipped.

**Live API tests** (`tests/test_api_live.py`) check the client against the real DMTools server. They're skipped unless you switch them on:

```bash
DMTOOLS_LIVE_TESTS=1 MPLBACKEND=Agg python -m pytest -m live -v     # schema checks only; no login needed
```

To read a record, set your credentials and a record id your account can read:

```bash
export DMTOOLS_EMAIL='your-email@example.com'
read -rs 'DMTOOLS_API_KEY?DMTools API key: '; export DMTOOLS_API_KEY
export DMTOOLS_TEST_RECORD_ID=19173
```

The create/update/delete and archive/restore tests **change live data**. They create their own records labelled `API TEST <id>` and delete them afterwards, but there is no test server, so they only run with `DMTOOLS_ALLOW_WRITES=1` as well.

GitHub Actions runs them on Python 3.10 and 3.12 for every push. Guidance for contributors and AI agents is in [`AGENTS.md`](AGENTS.md). Publishing to PyPI is described in [`howto/Setup_PyPi_Publish.md`](howto/Setup_PyPi_Publish.md).

### Stubs to replace

These are placeholders for data that lives in DMTools. The library never connects to the DMTools database itself.

- `tests/fixtures/display_values.json`: the distinct `color` and `style` values stored in DMTools Display nodes. For now it lists every value from the DMTools code, schema and dropdowns. Replace it with the result of a DMTools database query.
- `dmtools_libraries.style.load_choices(source=...)`: returns the built-in dropdown lists. A database or API source for the choices (dmtools#87) would plug in here.

## Licence

[MIT](LICENSE)
