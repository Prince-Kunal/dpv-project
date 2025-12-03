import subprocess
import sys
from pathlib import Path

def run_cmd(args):
    """Helper to run CLI command and capture output."""
    result = subprocess.run(
        [sys.executable, "-m", "dpv.cli"] + args,
        capture_output=True,
        text=True,
    )
    return result.returncode, result.stdout, result.stderr


def test_scan(tmp_path):
    # create small test project
    p = tmp_path / "proj"
    p.mkdir()
    (p / "a.py").write_text("import b\n")
    (p / "b.py").write_text("")

    code, out, err = run_cmd(["scan", str(p)])
    assert code == 0
    assert "Scanned" in out
    assert "files" in out


def test_graph_ascii(tmp_path):
    p = tmp_path / "proj"
    p.mkdir()
    (p / "__init__.py").write_text("")
    (p / "a.py").write_text("import b\n")
    (p / "b.py").write_text("")

    code, out, err = run_cmd(["graph", str(p), "--ascii"])
    assert code == 0
    assert "a.py" in out


def test_report_json(tmp_path):
    p = tmp_path / "proj"
    p.mkdir()
    (p / "a.py").write_text("import b\n")
    (p / "b.py").write_text("")

    out_json = tmp_path / "report.json"

    code, out, err = run_cmd(["report", str(p), "--json", str(out_json)])
    assert code == 0
    assert out_json.exists()