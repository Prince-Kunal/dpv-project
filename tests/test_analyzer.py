from dpv.graph import DependencyGraph
from dpv.analyzer import find_cycles, find_dead_modules

def test_find_simple_cycle():
    g = DependencyGraph()
    g.add_edge("A", "B")
    g.add_edge("B", "A")

    cycles = find_cycles(g)
    # Normalize to avoid order issues
    assert any(set(cycle) == {"A", "B"} for cycle in cycles)


def test_find_disjoint_cycles():
    g = DependencyGraph()
    g.add_edge("A", "B")
    g.add_edge("B", "A")
    g.add_edge("C", "D")
    g.add_edge("D", "C")

    cycles = find_cycles(g)
    assert len(cycles) == 2
    assert any(set(c) == {"A", "B"} for c in cycles)
    assert any(set(c) == {"C", "D"} for c in cycles)


def test_find_dead_modules():
    g = DependencyGraph()
    g.add_edge("A", "B")
    g.add_edge("B", "C")
    g.add_node("D")  # D is isolated

    dead = find_dead_modules(g, entrypoints=["A"])
    assert "D" in dead
    assert "A" not in dead
    assert "B" not in dead
    assert "C" not in dead  # C is used (imported by B)