"""Pytest configuration and fixtures."""

import os
import sys
from pathlib import Path

# Headless SDL so window/render tests run on CI and machines without display.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

sys.path.insert(0, str(Path(__file__).parent.parent))
