# dmtools_libraries
Create pip installable libraries for creating consistent dark matter charts

## Examples

Notebooks in [`examples/`](examples/), each with an "Open in Colab" badge:

- [`01_colours_and_styles`](examples/01_colours_and_styles.ipynb): Display colours and styles, dropdown lists, transparency, layering, validation.
- [`02_render_a_plot`](examples/02_render_a_plot.ipynb): drawing a plot and legend with `render_plot_core`.
- [`03_dmtools_api`](examples/03_dmtools_api.ipynb): the API client, the schema table, errors and logging.

Install in Colab with `%pip install "git+https://github.com/BrownParticleAstro/dmtools_libraries.git"`.

## Running the tests

```bash
pip install -e ".[test]"
MPLBACKEND=Agg python -m pytest
```

## Stubs to replace

- `tests/fixtures/display_values.json`: placeholder for the distinct `color`/`style` values stored in DMTools Display nodes. Replace with the result of a DMTools database query.
- `dmtools_libraries.style.load_choices(source=...)`: returns the built-in dropdown lists. A database or API source for the choices (dmtools#87) would plug in here.
