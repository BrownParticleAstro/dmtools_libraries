"""Basic checks that the package and the test fixtures are in order."""
import importlib


def test_package_imports():
    pkg = importlib.import_module("dmtools_libraries")
    for name in pkg.__all__:
        assert hasattr(pkg, name), f"{name} is in __all__ but not importable"


def test_display_values_fixture_shape(display_values):
    assert display_values["_source"].startswith("STUB")
    for key in ("color", "style"):
        values = display_values[key]
        assert values, f"no {key} values"
        assert all(isinstance(v, str) and v for v in values)
        assert len(values) == len(set(values)), f"duplicate {key} values"
