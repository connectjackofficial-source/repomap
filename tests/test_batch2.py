"""Tests for repomap batch 2: duplicate_finder and import_graph."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from repomap.core import duplicate_finder, import_graph


def test_duplicate_finder():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "a.py").write_text(
            "def f():\n    return 1\n\ndef g():\n    return 2\n",
            encoding="utf-8")
        (root / "b.py").write_text(
            "def f():\n    return 1\n\ndef g():\n    return 2\n",
            encoding="utf-8")
        (root / "c.py").write_text("x = 99\n", encoding="utf-8")
        hits = duplicate_finder(root)
        assert len(hits) == 1, hits
        assert hits[0]["similarity"] >= 0.9, hits
        assert {hits[0]["a"], hits[0]["b"]} == {"a.py", "b.py"}, hits
    print("test_duplicate_finder: ok")


def test_import_graph_and_cycle():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "mod_a.py").write_text("import mod_b\n", encoding="utf-8")
        (root / "mod_b.py").write_text(
            "from mod_a import helper\n", encoding="utf-8")
        g = import_graph(root)
        assert g["modules"]["mod_a.py"] == ["mod_b"]
        assert g["modules"]["mod_b.py"] == ["mod_a"]
        assert len(g["cycles"]) == 1, g["cycles"]
    print("test_import_graph_and_cycle: ok")


if __name__ == "__main__":
    test_duplicate_finder()
    test_import_graph_and_cycle()
    print("repomap batch2 tests passed")
