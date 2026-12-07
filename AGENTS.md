# AGENTS.md

Guidance for AI coding agents working in this repository. `CLAUDE.md` is a symlink to this file. Edit `AGENTS.md` only.

## What this is

`dmtools_libraries` is a pip-installable Python package for drawing consistent dark matter limit charts with matplotlib, and for talking to the DMTools external API (`https://app.dmtools.brown.edu/external_api`). For now it is installed from GitHub; it will move to PyPI later (see "How the package is distributed").

## Layout

| Path | Purpose |
|------|---------|
| `src/dmtools_libraries/__init__.py` | Public API: re-exports and `__all__` |
| `src/dmtools_libraries/client.py` | `APIClient`: CRUD, archive and schema calls against the DMTools API |
| `src/dmtools_libraries/helpers.py` | Mass unit conversion (`convert_mass_units`) and axis labels (`get_x_label`) |
| `src/dmtools_libraries/style.py` | Display colour/style strings -> matplotlib kwargs (`trace_kwargs`), validation (`is_valid_color`, `is_valid_style`) and dropdown lists (`COLOR_CHOICES`, `STYLE_CHOICES`). Rules: issue #4. The only place colours and styles are interpreted. |
| `src/dmtools_libraries/schema_utilities.py` | `schema_table_html` / `display_schema`: show the API's node schema as an HTML table in notebooks. IPython is imported only inside `display_schema`. |
| `src/dmtools_libraries/render_core.py` | `render_plot_core` / `render_legend_core`: async, context-agnostic plot and legend renderers (base64 or figure output). Styles come from `trace_kwargs`. |
| `examples/` | Clean demo notebooks (Colab badge, `pip install` from GitHub, no outputs committed): `01_colours_and_styles`, `02_render_a_plot`, `03_dmtools_api`. |
| `tests/` | pytest suite. `tests/fixtures/display_values.json` is a stub (see "Stubs to replace"). `tests/baseline/` holds reference images. |
| `test/`, `testing/` | Colab/Jupyter notebooks used for manual testing (not pytest). |
| `howto/Setup_PyPi_Publish.md` | How releases reach PyPI |
| `archive/` | Old notes. Don't update. |
| `.github/workflows/test.yml` | Runs pytest on Python 3.10 and 3.12 on every push and pull request |
| `.github/workflows/publish.yml` | Builds and publishes to PyPI when a GitHub release is published |

The package uses the `src/` layout with setuptools (`pyproject.toml`). It must support Python 3.10, the minimum in `pyproject.toml`, set by DMTools: it pins `matplotlib==3.10.1`, which needs Python 3.10. Colab runs a newer Python, so syntax newer than 3.10 would work there and break in DMTools. Don't add dependencies or version bounds that DMTools' `matplotlib==3.10.1` can't satisfy; the `test` extra pins that version so tests (and reference images) match DMTools.

## Working on the code

```bash
pip install -e .            # editable install
python -c "import dmtools_libraries"   # quick smoke check
python -m build && twine check dist/*  # check the package builds
```

- Keep the public API in `__init__.py` and `__all__` in sync when adding or renaming exported functions. `render_plot_core` is not currently exported; import it from `dmtools_libraries.render_core`.
- Use absolute imports inside the package (`from dmtools_libraries.style import ...`), matching `render_core.py`.
- `render_plot_core` must stay context-agnostic: it receives plot data, it doesn't fetch it. Notebooks and the web app both call it.
- Stored Display nodes use the colour and style strings `style.py` accepts. Don't remove accepted values or aliases, or change what one draws, without agreeing it on issue #4 (or a follow-up): `tests/fixtures/display_values.json` and the image test guard this. Adding new values is fine.
- `COLOR_CHOICES` / `STYLE_CHOICES` feed the DMTools dropdowns. Every entry must be a canonical name (`parse_style(s) == s`); changing them affects the DMTools UI.
- Layering is set with an explicit `zorder` in `trace_kwargs` (`style.ZORDER`: line 2, marker 3; fills `1 - alpha`, so darker fills sit beneath lighter ones and all fills below lines), never by reordering how displays are drawn. Always pass the `plot` / `fill` dicts through unchanged so the zorder reaches matplotlib.
- Accepted colours and marker symbols come from matplotlib (`is_color_like`, `Line2D.markers`), never hand-copied lists. Only the legacy codes and the dropdown lists are written out.
- Decide whether to fill with `kind == "fill"`, never by comparing the raw style string (`Fill`, `fill-light` etc. are fills too).
- New runtime imports must be added to `dependencies` in `pyproject.toml`.
- Code must survive `importlib.reload`: the notebooks reload the package, so anything done when a module is imported (adding handlers, writing files, network calls) runs again each time. Do such things lazily, or guard against doing them twice.
- Notebook-only packages (IPython) are imported inside the function that needs them, never at module level, so they don't become dependencies.
- Don't configure logging at import time. `client.py` only adds a handler when the caller passes `log_level` or `suppress_logs=True`. Otherwise Python's default shows warnings and errors only.

## APIClient behaviour

- Methods don't raise on failure. They return a dict such as `{"success": False, "error": ...}` (plus `status_code` for HTTP errors). Check for that before using the result.
- Successful replies differ by method: GET methods (`read`, `archive`, `archive_reverse`, `schema`) return the API's JSON as is; POST methods (`create`, `update`, `delete`) wrap it as `{"status_code": ..., "message": <json>}`.
- `schema()` needs no valid credentials.

## Testing

Run the pytest suite before every push; GitHub Actions runs it too (`test.yml`, Python 3.10 and 3.12):

```bash
pip install -e ".[test]"
MPLBACKEND=Agg python -m pytest
```

Tests must run offline: no network, no database.

`tests/test_notebooks.py` runs every notebook in `examples/` against the local code, skipping cells tagged `install`, `network` or `secrets`. Tag any new cell that installs, calls the API or reads Colab secrets. Notebooks are committed without outputs; check their figures by running them before pushing.

`tests/test_style_image.py` compares a drawing with `tests/baseline/legacy_colors.png`, and only runs with the pinned matplotlib (3.10.1). After an intended change to how styles draw, regenerate it with `DMTOOLS_UPDATE_BASELINE=1 MPLBACKEND=Agg python -m pytest tests/test_style_image.py`, look at the new image, and commit it. Never regenerate just to make a failing test pass without understanding why it failed. For changes that touch the API client or packaging, also:

1. Install into a throwaway virtual environment (outside the repo) both ways: `pip install <repo>` (catches files missing from the built package, such as `certs/*.pem`) and `pip install -e <repo>` (how the notebooks install it).
2. Check `import dmtools_libraries` works, then call `APIClient("a@b.com", "x").schema()` against the live server. It needs no real credentials.
3. If TLS or `client.py` networking changed, also check that bad certificates are still refused: point a client's `api_url` at `https://self-signed.badssl.com` and `https://expired.badssl.com` and confirm the error mentions `CERTIFICATE_VERIFY_FAILED`.

**Never call `create`, `update`, `delete`, `archive` or `archive_reverse` when testing.** There is no test server: they change real data. Use `schema()`, or `read()` only with the user's permission.

`tests/test_api_live.py` (issue #2) is the exception, and it's opt-in: skipped unless `DMTOOLS_LIVE_TESTS=1`. With that set, only the no-login schema tests run. `test_read_data` also needs `DMTOOLS_EMAIL` / `DMTOOLS_API_KEY`, and the write tests (create/update/delete, archive/restore) also need `DMTOOLS_ALLOW_WRITES=1`. Agents may run `DMTOOLS_LIVE_TESTS=1` without credentials. Never set `DMTOOLS_ALLOW_WRITES=1`, or supply credentials, unless the user asks for that run. Keep the write tests self-cleaning (create their own records, delete them in `finally`).

## Git workflow

For now, commit small changes directly to `main` and push; no feature branches or pull requests. Every push to `main` reaches notebook users the next time they run, so test (see above) before pushing. The GitHub CLI (`gh`) is set up for issues.

## Stubs to replace

Placeholders for data that lives in DMTools and isn't available here. Each is marked `STUB`; don't connect the package to the DMTools database or API to fill them.

- `tests/fixtures/display_values.json`: the distinct `color`/`style` values stored in DMTools Display nodes. Currently every value from the DMTools code, schema enums and dropdowns (issue #4). Replace with the result of a DMTools database query.
- `style.load_choices(source=...)`: returns the `COLOR_CHOICES` / `STYLE_CHOICES` constants. If the choices move into the DMTools database (dmtools#87), the caller would pass the data in through `source`; this package still mustn't query the database itself.

## Known gaps

- The DMTools server doesn't send its intermediate certificate, so `client.py` verifies TLS against certifi's roots plus a bundled copy in `src/dmtools_libraries/certs/` (SSL.com TLS Issuing RSA CA R1, valid to 2032). Remove the workaround once the server sends its full chain. If the server's certificate moves to a different issuer, verification will fail until the bundled file is updated. Never "fix" that by setting `verify=False`. Tracked in issue #5: https://github.com/BrownParticleAstro/dmtools_libraries/issues/5

Fix these only when asked, or when the task touches them.

## How the package is distributed

**Now: installed from GitHub.** The package is not on PyPI yet. Users test it in Google Colab with the notebooks in `test/` and `testing/`, which:

1. read a GitHub token from the Colab secret `github_token`,
2. clone `main` of `BrownParticleAstro/dmtools_libraries` into `/content/dmtools_libraries`,
3. run `pip install -e /content/dmtools_libraries`,
4. read the DMTools credentials from the Colab secrets `DM_TOOLS_EMAIL` and `DM_TOOLS`.

So whatever is pushed to `main` is what users get the next time they run a notebook. Keep `main` importable, and don't push half-finished changes that break the notebooks.

**Later: PyPI.** Once the package is stable, it will be published to PyPI under the `andrewcgaitskell` PyPI account. Publishing is automated: bump `version` in `pyproject.toml`, commit, then publish a GitHub release with a matching tag (for example `v0.1.1`). PyPI never accepts the same version twice, so always bump before releasing. Don't create releases or push tags unless the user asks. See `howto/Setup_PyPi_Publish.md`.

## Secrets

Never commit DMTools API keys, GitHub tokens or user emails, including inside notebook outputs. Notebooks must read them from Colab secrets, never hard-code them. Clear notebook outputs that contain credentials before committing.
