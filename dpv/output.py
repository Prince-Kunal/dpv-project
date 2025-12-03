"""Output utilities for dependency graphs."""

import json
from typing import List, Optional

from dpv.graph import DependencyGraph


def print_ascii_tree(graph: DependencyGraph, roots: Optional[List[str]] = None, depth_limit: int = 5):
    """Print a readable ASCII dependency tree.
    
    Args:
        graph: The dependency graph to visualize
        roots: Optional list of root nodes. If None, uses nodes with indegree 0.
        depth_limit: Maximum depth to prevent infinite recursion
    """
    # Determine roots if not provided
    if roots is None:
        # Compute indegree
        indegree = {node: 0 for node in graph.nodes()}
        for node in graph.nodes():
            for neighbor in graph.neighbors(node):
                indegree[neighbor] = indegree.get(neighbor, 0) + 1
        roots = [node for node, degree in indegree.items() if degree == 0]
        roots = sorted(roots) if roots else graph.nodes()[:1]  # Fallback to first node if no roots
    
    visited_in_path = set()
    visited_printed = set()
    
    def print_node(node: str, prefix: str = "", is_last: bool = True, depth: int = 0):
        if depth > depth_limit:
            print(f"{prefix}... (depth limit reached)")
            return
        
        # Check for cycles
        is_cycle = node in visited_in_path
        cycle_marker = " (cycle)" if is_cycle else ""
        
        # Print the node
        connector = "└── " if is_last else "├── "
        print(f"{prefix}{connector}{node}{cycle_marker}")
        
        # Skip children if cycle detected or already printed
        if is_cycle or node in visited_printed:
            return
        
        visited_printed.add(node)
        visited_in_path.add(node)
        
        # Get and sort neighbors
        neighbors = graph.neighbors(node)
        if neighbors:
            new_prefix = prefix + ("    " if is_last else "│   ")
            for i, neighbor in enumerate(neighbors):
                is_last_neighbor = (i == len(neighbors) - 1)
                print_node(neighbor, new_prefix, is_last_neighbor, depth + 1)
        
        visited_in_path.remove(node)
    
    # Print each root
    for i, root in enumerate(roots):
        if i > 0:
            print()  # Blank line between trees
        print_node(root, "", True, 0)


def export_dot(graph: DependencyGraph, file_path: str):
    """Export graph to DOT format.
    
    Args:
        graph: The dependency graph to export
        file_path: Path to write the DOT file
    """
    lines = ["digraph {"]
    
    # Add all edges
    for node in graph.nodes():
        for neighbor in graph.neighbors(node):
            # Escape quotes in node names for DOT format
            node_escaped = f'"{node.replace('"', '\\"')}"'
            neighbor_escaped = f'"{neighbor.replace('"', '\\"')}"'
            lines.append(f"  {node_escaped} -> {neighbor_escaped};")
    
    lines.append("}")
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))


def write_json_report(graph: DependencyGraph, cycles: List[List[str]], dead: List[str], file_path: str):
    """Write a JSON report containing graph analysis results.
    
    Args:
        graph: The dependency graph
        cycles: List of cycles found in the graph
        dead: List of dead modules
        file_path: Path to write the JSON file
    """
    report = {
        "cycles": cycles,
        "dead_modules": dead,
        "graph": graph.to_adjacency_dict()
    }
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)

