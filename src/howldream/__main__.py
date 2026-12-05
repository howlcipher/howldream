"""Expose the HowlDream console CLI through Python's module launcher."""

from howldream.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
