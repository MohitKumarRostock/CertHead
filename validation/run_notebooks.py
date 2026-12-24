"""Execute the introductory notebooks in fresh kernels. Discard every output."""
from pathlib import Path
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("01-verify-wind", "02-private-head", "03-monitor-renew")


def run_all():
    for name in NAMES:
        path = ROOT / "notebooks" / (name + ".ipynb")
        nb = nbformat.read(path, as_version=4)
        nbformat.validate(nb)
        code = [cell for cell in nb.cells if cell.cell_type == "code"]
        if not code or code[0].source.strip() != "%pip install -q certhead-ai==2.1.0":
            raise ValueError("Unexpected install instruction in " + path.name)
        if any(c.outputs or c.execution_count is not None for c in code):
            raise ValueError("Clear all notebook outputs before committing")
        with TemporaryDirectory() as work:
            NotebookClient(nb, kernel_name="python3", timeout=240,
                           allow_errors=False).execute(cwd=work)
        if any(c.execution_count is None for c in code):
            raise ValueError("A cell was skipped in " + path.name)
        print(f"Passed {name} ({len(code)} code cells)", flush=True)


if __name__ == "__main__":
    run_all()
