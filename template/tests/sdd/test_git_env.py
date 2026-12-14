"""A push from a worktree must never let the tests write to the real repo. Offline."""

import os
import subprocess
import sys
from pathlib import Path


def test_git_variables_are_cleared(tmp_path: Path) -> None:
    """With GIT_DIR set by a hook, loading the test setup removes it."""
    conftest = Path(__file__).with_name("conftest.py")
    code = f"import os, runpy; runpy.run_path({str(conftest)!r}); print([n for n in os.environ if n.startswith('GIT_')])"
    env = {**os.environ, "GIT_DIR": str(tmp_path), "GIT_WORK_TREE": str(tmp_path)}
    done = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True)
    assert done.stdout.strip() == "[]"
