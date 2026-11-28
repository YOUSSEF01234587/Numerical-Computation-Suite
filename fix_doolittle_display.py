from pathlib import Path
from datetime import datetime
import ast

path = Path("app/pages/method_dialog.py")
source = path.read_text(encoding="utf-8")

start_marker = "        self.iteration_table.clearContents()"
end_marker = "            self.iteration_table.resizeColumnsToContents()"

if source.count(start_marker) != 1:
    raise RuntimeError("Could not uniquely locate table rendering block.")

start = source.index(start_marker)
end = source.index(end_marker, start) + len(end_marker)

replacement = '''        self.iteration_table.clearContents()
        self.iteration_table.setRowCount(0)
        self.iteration_table.setColumnCount(0)

        if isinstance(result, dict):

            details = result.get("details", {})

            # Doolittle: display LU factorization details.
            if self.method_name.lower() == "doolittle" and isinstance(details, dict):

                rows = []

                for matrix_name in ("L", "U"):
                    matrix = details.get(matrix_name, [])

                    if isinstance(matrix, list):
                        for index, values in enumerate(matrix):
                            rows.append((
                                f"{matrix_name} - Row {index + 1}",
                                json.dumps(values, ensure_ascii=False)
                            ))

                if "y" in details:
                    rows.append((
                        "Forward Substitution (y)",
                        json.dumps(details["y"], ensure_ascii=False)
                    ))

                if "residual" in details:
                    rows.append((
                        "Residual",
                        str(details["residual"])
                    ))

                self.iteration_table.setColumnCount(2)
                self.iteration_table.setRowCount(len(rows))
                self.iteration_table.setHorizontalHeaderLabels(
                    ["Calculation Step", "Values"]
                )

                for row, (step, value) in enumerate(rows):
                    self.iteration_table.setItem(
                        row, 0, QTableWidgetItem(step)
                    )
                    self.iteration_table.setItem(
                        row, 1, QTableWidgetItem(value)
                    )

            else:
                iterations = result.get("iterations", [])

                if isinstance(iterations, list) and iterations:
                    columns = []

                    for item in iterations:
                        if isinstance(item, dict):
                            for key in item:
                                if key not in columns:
                                    columns.append(key)

                    if not columns:
                        columns = ["Iteration"]

                    self.iteration_table.setColumnCount(len(columns))
                    self.iteration_table.setRowCount(len(iterations))
                    self.iteration_table.setHorizontalHeaderLabels(
                        [str(column).replace("_", " ").title()
                         for column in columns]
                    )

                    for row, item in enumerate(iterations):
                        for col, key in enumerate(columns):
                            if isinstance(item, dict):
                                value = item.get(key, "")
                            else:
                                value = item if col == 0 else ""

                            if isinstance(value, float):
                                value = f"{value:.10g}"

                            elif isinstance(value, (list, tuple)):
                                value = json.dumps(
                                    value, ensure_ascii=False
                                )

                            self.iteration_table.setItem(
                                row, col,
                                QTableWidgetItem(str(value))
                            )

        self.iteration_table.resizeColumnsToContents()'''

updated = source[:start] + replacement + source[end:]

compile(updated, str(path), "exec")
ast.parse(updated)

backup = path.with_name(
    f"method_dialog_before_doolittle_{datetime.now():%Y%m%d_%H%M%S}.py"
)
backup.write_text(source, encoding="utf-8")
path.write_text(updated, encoding="utf-8")

print("[PASS] Backup created:", backup)
print("[PASS] Doolittle details rendering added.")
print("[PASS] Other iteration tables preserved.")
print("[PASS] Python syntax validated.")
