"""Entry point for running the disease spread simulation GUI."""

from __future__ import annotations

try:  # pragma: no cover - runtime convenience for script execution
    from .gui import launch_app
except ImportError:  # pragma: no cover
    from gui import launch_app


def main() -> None:
    """Run the Tkinter application."""

    launch_app()


if __name__ == "__main__":
    main()

