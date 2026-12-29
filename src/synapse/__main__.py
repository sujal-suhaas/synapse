"""Support python -m synapse from an installed environment."""

from .core.cli import main

raise SystemExit(main())
