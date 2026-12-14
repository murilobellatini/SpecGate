"""Keep the kit tests away from the real repo: a git hook exports GIT_ variables that point at it."""

import os

for name in [n for n in os.environ if n.startswith("GIT_")]:
    del os.environ[name]
