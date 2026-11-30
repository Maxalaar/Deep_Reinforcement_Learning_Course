"""Build the student notebook from the correction notebook.

Only travaux_diriges_correction.ipynb is maintained by hand. This script writes
travaux_diriges_student.ipynb from it:
    - in code cells, every block between the two marker lines

          # >>> solution
          ...
          # <<< solution

      is replaced by a TODO line and `raise NotImplementedError`, with the same
      indentation;
    - cells whose metadata contain the tag "correction" are removed (for example
      the answers to questions);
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
    r"^(?P<indent>[ \t]*)# >>> solution[^\n]*\n.*?^[ \t]*# <<< solution[^\n]*\n?",
    flags=re.MULTILINE | re.DOTALL,
)


def hide_solutions(source):
    """Replace every solution block by a TODO."""

    def replace(match):
        indent = match.group("indent")
        return (
            f"{indent}# TODO: complete this part\n{indent}raise NotImplementedError\n"
        )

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
    number_of_holes = sum(
        "".join(cell["source"]).count("# TODO: complete this part") for cell in cells
    )
    print(f"{STUDENT.name} written: {len(cells)} cells, {number_of_holes} parts to do")


if __name__ == "__main__":
    main()
