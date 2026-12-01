"""Tests for repomap batch 5: DOT export and docstring coverage."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from repomap.core import render_dot, docstring_coverage


def test_render_dot_marks_cycles():
    graph = {
        "modules": {"pkg/a.py": ["pkg.b"], "pkg/b.py": ["pkg.a"],
                    "pkg/c.py": ["os", "pkg.a"]},
        "cycles": [["pkg/a.py", "pkg/b.py", "pkg/a.py"]],
    }
    dot = render_dot(graph, "demo")
    assert dot.startswith("digraph demo {") and dot.rstrip().endswith("}")
    a_line = next(l for l in dot.splitlines() if 'label="pkg/a.py"' in l)
    c_line = next(l for l in dot.splitlines() if 'label="pkg/c.py"' in l)
    assert "#c00" in a_line
    assert "#c00" not in c_line
    # sibling imports become edges; the stdlib import 'os' does not
    assert len([l for l in dot.splitlines() if "->" in l]) == 3
    assert not any("os" in l for l in dot.splitlines() if "->" in l)
    print("test_render_dot_marks_cycles: ok")


def test_docstring_coverage_counts_public_defs(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "mod.py").write_text(
        '"""Module doc."""\n'
        "class Documented:\n"
        '    """Has a doc."""\n'
        "    def __init__(self):\n"
        "        pass\n"
        "def bare(x):\n"
        "    return x\n"
        "def covered(x):\n"
        '    """Explains itself."""\n'
        "    return x\n",
        encoding="utf-8")
    rep = docstring_coverage(tmp_path)
    # class Documented + bare + covered; __init__ is skipped
    assert rep["defs"] == 3
    assert rep["documented"] == 2
    assert rep["coverage"] == 0.667
    assert [u["name"] for u in rep["undocumented"]] == ["bare"]
    assert rep["undocumented"][0]["file"] == "pkg/mod.py"
    print("test_docstring_coverage_counts_public_defs: ok")


if __name__ == "__main__":
    import shutil
    test_render_dot_marks_cycles()
    d = tempfile.mkdtemp()
    try:
        test_docstring_coverage_counts_public_defs(Path(d))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print("repomap batch5 tests passed")
