"""Tests for repomap batch 4: mermaid render and complexity."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from repomap.core import FileMap, Symbol, render_mermaid, python_complexity


def test_render_mermaid_flowchart():
    fms = [
        FileMap(path="src/core.py",
                symbols=[Symbol("load", "function", 1),
                         Symbol("save", "function", 9)]),
        FileMap(path="src/util.py", symbols=[Symbol("helper", "function", 3)]),
        FileMap(path="README.md", symbols=[]),
    ]
    md = render_mermaid(fms, "demo")
    assert md.startswith("```mermaid") and md.endswith("```")
    assert "root[\"demo\"]" in md
    assert "\"src/\"" in md
    assert "src/core.py · 2 sym" in md
    assert "README.md · 0 sym" in md
    print("test_render_mermaid_flowchart: ok")


def test_python_complexity_counts_branches():
    src = (
        "def simple(x):\n"
        "    return x\n"
        "def nested(x):\n"
        "    if x > 0:\n"
        "        for i in range(x):\n"
        "            if i % 2:\n"
        "                return i\n"
        "    return -1\n"
    )
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "sample.py"
        p.write_text(src, encoding="utf-8")
        rep = python_complexity(p)
    by_name = {f["name"]: f["complexity"] for f in rep["functions"]}
    assert by_name["simple"] == 1
    assert by_name["nested"] == 4  # base + if + for + inner if
    assert rep["file_total"] == 5
    print("test_python_complexity_counts_branches: ok")


if __name__ == "__main__":
    test_render_mermaid_flowchart()
    test_python_complexity_counts_branches()
    print("repomap batch4 tests passed")
