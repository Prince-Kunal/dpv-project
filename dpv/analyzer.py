"""Graph analysis utilities for dependency graphs."""

from pathlib import Path
from typing import Dict, List, Optional

from dpv.graph import DependencyGraph


def find_cycles(graph: DependencyGraph) -> List[List[str]]:
    """Find all cycles in the dependency graph using DFS.
    
    Args:
        graph: The dependency graph to analyze
        
    Returns:
        List of cycles, where each cycle is a list of nodes.
        Cycles are normalized to start at the lexicographically smallest node.
    """
    cycles = []
    visited = set()
    rec_stack = set()
    path = []
    
    def dfs(node: str):
        if node in rec_stack:
            # Found a cycle
            cycle_start_idx = path.index(node)
            cycle = path[cycle_start_idx:] + [node]
            # Normalize: rotate to start at lexicographically smallest node
            cycle_nodes = cycle[:-1]  # Exclude duplicate last node
            if cycle_nodes:
                min_idx = min(range(len(cycle_nodes)), key=lambda i: cycle_nodes[i])
                normalized_cycle = cycle_nodes[min_idx:] + cycle_nodes[:min_idx] + [cycle_nodes[min_idx]]
                cycles.append(normalized_cycle)
            return
        
        if node in visited:
            return
        
        visited.add(node)
        rec_stack.add(node)
        path.append(node)
        
        for neighbor in graph.neighbors(node):
            dfs(neighbor)
        
        path.pop()
        rec_stack.remove(node)
    
    for node in graph.nodes():
        if node not in visited:
            dfs(node)
    
    # Remove duplicate cycles (same cycle, different starting point)
    unique_cycles = []
    seen_cycles = set()
    for cycle in cycles:
        # Normalize cycle representation: use tuple of nodes (excluding duplicate last)
        cycle_tuple = tuple(cycle[:-1])
        if cycle_tuple not in seen_cycles:
            seen_cycles.add(cycle_tuple)
            unique_cycles.append(cycle)
    
    return unique_cycles


def find_dead_modules(graph: DependencyGraph, entrypoints: Optional[List[str]] = None) -> List[str]:
    """Find modules with no incoming dependencies (dead code).
    
    Args:
        graph: The dependency graph to analyze
        entrypoints: Optional list of entry point modules to exclude from dead modules
        
    Returns:
        List of module names with indegree 0, excluding entrypoints
    """
    if entrypoints is None:
        entrypoints = []
    
    entrypoints_set = set(entrypoints)
    
    # Compute indegree for all nodes
    indegree = {node: 0 for node in graph.nodes()}
    
    for node in graph.nodes():
        for neighbor in graph.neighbors(node):
            indegree[neighbor] = indegree.get(neighbor, 0) + 1
    
    # Find nodes with indegree 0 that are not entrypoints
    dead_modules = [
        node for node, degree in indegree.items()
        if degree == 0 and node not in entrypoints_set
    ]
    
    return sorted(dead_modules)


def compute_module_metrics(
    graph: DependencyGraph,
    path_map: Optional[Dict[str, Path]] = None
) -> Dict[str, Dict]:
    """Compute metrics for each module in the graph.
    
    Args:
        graph: The dependency graph to analyze
        path_map: Optional mapping of module names to file paths for line counting
        
    Returns:
        Dictionary mapping module name to metrics dict with keys:
        - in_degree: Number of incoming edges
        - out_degree: Number of outgoing edges
        - lines: Number of lines in file (if path_map provided and file exists)
    """
    metrics = {}
    
    # Compute indegree for all nodes
    indegree = {node: 0 for node in graph.nodes()}
    
    for node in graph.nodes():
        for neighbor in graph.neighbors(node):
            indegree[neighbor] = indegree.get(neighbor, 0) + 1
    
    # Compute metrics for each node
    for node in graph.nodes():
        node_metrics = {
            'in_degree': indegree.get(node, 0),
            'out_degree': len(graph.neighbors(node))
        }
        
        # Add lines if path_map is provided
        if path_map and node in path_map:
            file_path = path_map[node]
            if isinstance(file_path, Path):
                try:
                    if file_path.exists():
                        with open(file_path, 'r', encoding='utf-8') as f:
                            node_metrics['lines'] = sum(1 for _ in f)
                except (OSError, IOError):
                    pass
        
        metrics[node] = node_metrics
    
    return metrics

