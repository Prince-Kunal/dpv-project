from dpv.graph import DependencyGraph, build_graph
from dpv.models import ImportRecord


def test_dependency_graph_basic_edges():
    g = DependencyGraph()

    g.add_edge("A", "B")
    g.add_edge("A", "C")

    adj = g.to_adjacency_dict()

    assert "A" in adj
    assert set(adj["A"]) == {"B", "C"}
    assert "B" in adj
    assert "C" in adj
    assert adj["B"] == []
    assert adj["C"] == []


def test_build_graph_from_import_records():
    import_records_by_file = {
        "a.py": [
            ImportRecord("import", "b", [], 1, "a.py"),
            ImportRecord("import", "c", [], 2, "a.py"),
        ],
        "b.py": [
            ImportRecord("import", "c", [], 1, "b.py"),
        ],
        "c.py": [],
    }

    g = build_graph(import_records_by_file, module_map=None)
    adj = g.to_adjacency_dict()

    assert set(adj["a.py"]) == {"b", "c"}
    assert set(adj["b.py"]) == {"c"}
    assert adj["c.py"] == []


def test_graph_neighbors_and_nodes():
    g = DependencyGraph()
    g.add_edge("X", "Y")
    g.add_edge("X", "Z")

    assert set(g.neighbors("X")) == {"Y", "Z"}
    assert "X" in g.nodes()
    assert "Y" in g.nodes()
    assert "Z" in g.nodes()