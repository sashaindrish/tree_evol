"""Launch tests: start the game the way a user does, with and without venv."""

import ast
import os
import subprocess
import sys
from pathlib import Path

import pytest

from src import main as main_mod

ROOT = Path(__file__).parent.parent
VENV_EXISTS = any(p.exists() for p in main_mod.VENV_PYTHONS)
HEADLESS = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")


def _run(python, *flags):
    return subprocess.run([python, *flags, "src/main.py", "--frames", "30"],
                          cwd=ROOT, env=HEADLESS, capture_output=True,
                          text=True, timeout=90)


@pytest.mark.skipif(not VENV_EXISTS, reason="project venv not created")
def test_launch_with_python_that_lacks_numpy():
    """System python without numpy (venv not activated) must still start.

    `-S` disables site-packages, so numpy/pygame are guaranteed missing,
    which reproduces `python src/main.py` from a non-activated shell.
    """
    base = getattr(sys, "_base_executable", None) or sys.executable
    res = _run(base, "-S")
    assert res.returncode == 0, res.stdout + res.stderr
    assert "ModuleNotFoundError" not in res.stderr


def test_clear_message_when_no_venv(monkeypatch, tmp_path):
    """Without deps and without venv: readable hint, not a traceback."""
    monkeypatch.setitem(sys.modules, "numpy", None)  # makes `import numpy` fail
    monkeypatch.setattr(main_mod, "VENV_PYTHONS", (tmp_path / "nope",))
    with pytest.raises(SystemExit) as exc:
        main_mod.ensure_dependencies()
    assert "setup_env" in str(exc.value)
    assert "numpy" in str(exc.value)


def test_no_relaunch_when_deps_present(monkeypatch):
    called = []
    monkeypatch.setattr(subprocess, "call", lambda *a, **k: called.append(a))
    main_mod.ensure_dependencies()
    assert not called


def _third_party_imports():
    stdlib = set(sys.stdlib_module_names)
    found = set()
    for path in (ROOT / "src").glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names = [node.module]
            else:
                continue
            for n in names:
                top = n.split(".")[0]
                if top not in stdlib and top != "src":
                    found.add(top)
    return found


def test_every_import_is_in_requirements():
    """Any third-party module used in src/ must be listed in requirements.txt."""
    pkg_for = {"pygame": "pygame-ce", "numpy": "numpy"}
    reqs = (ROOT / "requirements.txt").read_text().lower()
    for mod in _third_party_imports():
        assert pkg_for.get(mod, mod).lower() in reqs, f"{mod} not in requirements.txt"


def test_requirements_installed_in_current_env():
    import numpy  # noqa: F401
    import pygame  # noqa: F401
