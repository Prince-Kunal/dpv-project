from dpv.graph import DependencyGraph
from dpv.output import export_dot, write_json_report
import json
import os

def test_export_dot(tmp_path):
    g = DependencyGraph()
    g.add_edge("A", "B")
    g.add_edge("B", "C")

    out = tmp_path / "graph.dot"
    export_dot(g, str(out))

    text = out.read_text()
    assert "A" in text
    assert "B" in text
    assert "\"A\" -> \"B\"" in text


def test_write_json_report(tmp_path):
    g = DependencyGraph()
    g.add_edge("a", "b")
    g.add_edge("b", "c")

    cycles = [["a", "b"]]
    dead = ["unused"]

    out = tmp_path / "report.json"
    write_json_report(g, cycles, dead, str(out))

    data = json.loads(out.read_text())
    assert data["cycles"] == [["a", "b"]]
    assert data["dead_modules"] == ["unused"]
    assert data["graph"]["a"] == ["b"]