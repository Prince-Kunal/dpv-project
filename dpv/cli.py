"""Command-line interface for dependency analysis."""

import argparse
import sys
from pathlib import Path

from dpv.analyzer import find_cycles, find_dead_modules
from dpv.graph import build_graph
from dpv.output import export_dot, print_ascii_tree, write_json_report
from dpv.parser import extract_imports
from dpv.scanner import iter_py_files


def cmd_scan(args):
    """Scan Python files and extract imports."""
    root = Path(args.root)
    if not root.exists():
        print(f"Error: {root} does not exist", file=sys.stderr)
        sys.exit(1)
    
    file_count = 0
    import_count = 0
    
    try:
        for py_file in iter_py_files(root):
            file_count += 1
            imports = extract_imports(py_file)
            import_count += len(imports)
    except Exception as e:
        print(f"Error during scan: {e}", file=sys.stderr)
        sys.exit(1)
    
    print(f"Scanned {file_count} files, found {import_count} imports.")


def cmd_graph(args):
    """Build and visualize dependency graph."""
    root = Path(args.root)
    if not root.exists():
        print(f"Error: {root} does not exist", file=sys.stderr)
        sys.exit(1)
    
    # Collect import records
    import_records_by_file = {}
    try:
        for py_file in iter_py_files(root):
            imports = extract_imports(py_file)
            if imports:
                import_records_by_file[str(py_file)] = imports
    except Exception as e:
        print(f"Error during parsing: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Build graph
    try:
        graph = build_graph(import_records_by_file)
    except Exception as e:
        print(f"Error building graph: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Output based on flags
    if args.ascii:
        try:
            print_ascii_tree(graph)
        except Exception as e:
            print(f"Error printing tree: {e}", file=sys.stderr)
            sys.exit(1)
    
    if args.dot:
        try:
            export_dot(graph, args.dot)
            print(f"DOT file written to {args.dot}")
        except Exception as e:
            print(f"Error writing DOT file: {e}", file=sys.stderr)
            sys.exit(1)
    
    if not args.ascii and not args.dot:
        # Default: print ASCII tree if no output specified
        print_ascii_tree(graph)


def cmd_report(args):
    """Generate dependency analysis report."""
    root = Path(args.root)
    if not root.exists():
        print(f"Error: {root} does not exist", file=sys.stderr)
        sys.exit(1)
    
    # Collect import records
    import_records_by_file = {}
    try:
        for py_file in iter_py_files(root):
            imports = extract_imports(py_file)
            if imports:
                import_records_by_file[str(py_file)] = imports
    except Exception as e:
        print(f"Error during parsing: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Build graph
    try:
        graph = build_graph(import_records_by_file)
    except Exception as e:
        print(f"Error building graph: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Find cycles and dead modules
    try:
        cycles = find_cycles(graph)
        dead = find_dead_modules(graph)
    except Exception as e:
        print(f"Error analyzing graph: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Write JSON report if requested
    if args.json:
        try:
            write_json_report(graph, cycles, dead, args.json)
            print(f"Report written to {args.json}")
        except Exception as e:
            print(f"Error writing report: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        # Print summary if no JSON output
        print(f"Cycles found: {len(cycles)}")
        print(f"Dead modules: {len(dead)}")
        if cycles:
            print("\nCycles:")
            for cycle in cycles:
                print(f"  {' -> '.join(cycle)}")
        if dead:
            print(f"\nDead modules: {', '.join(dead)}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="Python dependency analyzer")
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # scan command
    scan_parser = subparsers.add_parser('scan', help='Scan Python files for imports')
    scan_parser.add_argument('root', type=str, help='Root directory to scan')
    
    # graph command
    graph_parser = subparsers.add_parser('graph', help='Build and visualize dependency graph')
    graph_parser.add_argument('root', type=str, help='Root directory to analyze')
    graph_parser.add_argument('--ascii', action='store_true', help='Print ASCII tree')
    graph_parser.add_argument('--dot', type=str, metavar='PATH', help='Write DOT file')
    
    # report command
    report_parser = subparsers.add_parser('report', help='Generate dependency analysis report')
    report_parser.add_argument('root', type=str, help='Root directory to analyze')
    report_parser.add_argument('--json', type=str, metavar='PATH', help='Write JSON report')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    if args.command == 'scan':
        cmd_scan(args)
    elif args.command == 'graph':
        cmd_graph(args)
    elif args.command == 'report':
        cmd_report(args)


if __name__ == "__main__":
    main()

