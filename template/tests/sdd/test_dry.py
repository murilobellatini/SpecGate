"""The dry rules find copies, unused files, unused names and long files, in more than one language."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "checks"))
import check_dry as dry  # noqa: E402

BLOCK = "".join(f"const a{i} = {i};\n" for i in range(dry.WINDOW))


def test_copies_in_one_and_two_files() -> None:
    """A repeated block is reported with both places; a single one is not."""
    assert dry.copies({"a.js": BLOCK}, {}) == []
    assert dry.copies({"a.js": BLOCK, "b.js": BLOCK}, {}) == ["a.js = b.js"]


def test_small_helper_written_twice() -> None:
    """The same one-line function in two files is reported; in one file it is not."""
    one = "const num = (n) => Math.round(n).toLocaleString('en');\n"
    assert dry.helpers({"a.js": one}, {}) == []
    assert dry.helpers({"a.js": one, "b.js": one.replace("num", "fmt")}, {}) == ["a.js = b.js"]


def test_orphan_file_and_dead_name() -> None:
    """A file and a name nobody mentions are reported; used ones are not."""
    text = {
        "used.js": "export function alive() {}\n",
        "lost.py": "def never_called():\n    pass\n",
        "main.py": "import used\nalive()\n",
    }
    code = {name: text[name] for name in ("used.js", "lost.py")}
    text["main.py"] += "used.js\n"
    assert dry.orphans(code, text) == ["lost.py"]
    assert dry.dead(code, text) == ["lost.py::never_called"]


def test_long_file_counts_in_steps() -> None:
    """Growing by another step adds a finding, so the baseline fails."""
    short, long, longer = (("x\n" * n) for n in (dry.MAX_LINES, dry.MAX_LINES + 1, dry.MAX_LINES + dry.STEP + 1))
    assert dry.length({"a.js": short}, {}) == []
    assert dry.length({"a.js": long}, {}) == ["a.js"]
    assert dry.length({"a.js": longer}, {}) == ["a.js", "a.js"]
