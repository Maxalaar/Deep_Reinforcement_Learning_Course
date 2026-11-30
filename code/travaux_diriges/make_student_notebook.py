"""Build the student notebook from the correction notebook.

Only travaux_diriges_correction.ipynb is maintained by hand. This script writes
travaux_diriges_student.ipynb from it:
    - in code cells, every block between the two marker lines

          # >>> solution: what the students must write
          ...
          # <<< solution

      is replaced by "# TODO: what the students must write" and
      `raise NotImplementedError`, with the same indentation;
    - cells whose metadata contain the tag "correction" are removed (for example
      explanations that would give the answer away);
    - all outputs are cleared;
    - " (correction)" is removed from the title.

Usage (from any folder):
    python code/travaux_diriges/make_student_notebook.py
"""

import json
import re
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
CORRECTION = FOLDER / "travaux_diriges_correction.ipynb"
STUDENT = FOLDER / "travaux_diriges_student.ipynb"

SOLUTION_BLOCK = re.compile(
    r"^(?P<indent>[ \t]*)# >>> solution:?(?P<instruction>[^\n]*)\n"
    r".*?^[ \t]*# <<< solution[^\n]*\n?",
    flags=re.MULTILINE | re.DOTALL,
)


def hide_solutions(source):
    """Replace every solution block by a TODO and raise NotImplementedError."""

    def replace(match):
        indent = match.group("indent")
        instruction = match.group("instruction").strip() or "complete this part"
        return f"{indent}# TODO: {instruction}\n{indent}raise NotImplementedError\n"

    return SOLUTION_BLOCK.sub(replace, source)


def main():
    notebook = json.loads(CORRECTION.read_text(encoding="utf-8"))
    cells = []
    for cell in notebook["cells"]:
        if "correction" in cell.get("metadata", {}).get("tags", []):
            continue
        source = "".join(cell["source"])
        if cell["cell_type"] == "code":
            source = hide_solutions(source)
            cell["outputs"] = []
            cell["execution_count"] = None
        cell["source"] = source.splitlines(keepends=True)
        cells.append(cell)
    title = "".join(cells[0]["source"]).replace(" (correction)", "", 1)
    cells[0]["source"] = title.splitlines(keepends=True)
    notebook["cells"] = cells
    STUDENT.write_text(
        json.dumps(notebook, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    number_of_parts = sum(
        "".join(cell["source"]).count("raise NotImplementedError")
        for cell in cells
        if cell["cell_type"] == "code"
    )
    print(f"{STUDENT.name} written: {len(cells)} cells, {number_of_parts} parts to do")


if __name__ == "__main__":
    main()
