"""Run the five demos sequentially from the repository root."""

from importlib import import_module

from . import layout, preview
from .layout import KEYS


def main():
    preview.sheet()
    for key in KEYS:
        import_module(f"vol2.{key}.run").main()
    layout.main()
    from . import inventory

    inventory.main()


if __name__ == "__main__":
    main()
