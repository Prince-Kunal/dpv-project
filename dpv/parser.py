"""AST-based parser for extracting import statements from Python files."""

import ast
from pathlib import Path
from typing import List

from dpv.models import ImportRecord
from dpv.scanner import read_file


def extract_imports(path: Path) -> List[ImportRecord]:
    """Extract all import statements from a Python file.
    
    Parses the file using AST and extracts:
    - Regular imports (import x)
    - From imports (from x import y)
    - Dynamic imports (__import__() and importlib.import_module())
    
    Args:
        path: Path to the Python file to parse
        
    Returns:
        List of ImportRecord objects, empty list on parse error
    """
    source = read_file(path)
    if not source:
        return []
    
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError:
        return []
    
    imports = []
    path_str = str(path)
    
    for node in ast.walk(tree):
        # Handle regular imports: import os, sys
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(
                    ImportRecord(
                        typ='import',
                        module=alias.name,
                        names=[],
                        lineno=node.lineno,
                        file=path_str
                    )
                )
        
        # Handle from imports: from os import path, from . import x
        elif isinstance(node, ast.ImportFrom):
            module_parts = []
            if node.level > 0:
                module_parts.append('.' * node.level)
            if node.module:
                module_parts.append(node.module)
            module_str = ''.join(module_parts) if module_parts else ''
            
            names = [alias.name for alias in node.names]
            imports.append(
                ImportRecord(
                    typ='from',
                    module=module_str,
                    names=names,
                    lineno=node.lineno,
                    file=path_str
                )
            )
        
        # Handle dynamic imports: __import__('module') or importlib.import_module('module')
        elif isinstance(node, ast.Call):
            module_name = None
            
            # Check for __import__('module')
            if isinstance(node.func, ast.Name) and node.func.id == '__import__':
                if node.args and isinstance(node.args[0], ast.Constant):
                    module_name = node.args[0].value
            
            # Check for importlib.import_module('module')
            elif isinstance(node.func, ast.Attribute):
                if (isinstance(node.func.value, ast.Name) and 
                    node.func.value.id == 'importlib' and
                    node.func.attr == 'import_module'):
                    if node.args and isinstance(node.args[0], ast.Constant):
                        module_name = node.args[0].value
            
            if module_name and isinstance(module_name, str):
                imports.append(
                    ImportRecord(
                        typ='dynamic',
                        module=module_name,
                        names=[],
                        lineno=node.lineno,
                        file=path_str
                    )
                )
    
    return imports

