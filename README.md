# dmtools_libraries
Create pip installable libraries for creating consistent dark matter charts

## Running the tests

```bash
pip install -e ".[test]"
MPLBACKEND=Agg python -m pytest
```

## Stubs to replace

- `tests/fixtures/display_values.json`: placeholder for the distinct `color`/`style` values stored in DMTools Display nodes. Replace with the result of a DMTools database query.
- `dmtools_libraries.style.load_choices(source=...)`: returns the built-in dropdown lists. A database or API source for the choices (dmtools#87) would plug in here.
