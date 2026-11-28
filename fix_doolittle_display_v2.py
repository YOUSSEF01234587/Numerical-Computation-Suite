from pathlib import Path
from datetime import datetime
import ast

path = Path("app/pages/method_dialog.py")
source = path.read_text(encoding="utf-8")

start_marker = "    def display_result(self, result):"
end_marker = "    # EXPORT PDF"

if source.count(start_marker) != 1:
    raise RuntimeError("display_result boundary is not unique.")

if source.count(end_marker) != 1:
    raise RuntimeError("EXPORT PDF boundary is not unique.")

start = source.index(start_marker)
end = source.index(end_marker, start)

# Preserve the existing PDF section and all methods after it.
replacement = '''    def display_result(self, result):

        self.result_output.clear()

        self.result_output.append(
            f"METHOD: {self.method_name}\\\\n" + "=" * 65
        )

        if isinstance(result, dict):
            for key, value in result.items():
                formatted = json.dumps(
                    value,
                    indent=2,
                    ensure_ascii=False,
                    default=str
                )
                self.result_output.append(
                    f"\\\\n{key.upper()}\\\\n{formatted}"
                )
        else:
            self.result_output.append(str(result))

        self.result_output.append(
            "\\\\n" + "=" * 65 + "\\\\nCalculation completed."
        )

        table = self.iteration_table
        table.clearContents()
        table.setRowCount(0)
        table.setColumnCount(0)

        if not isinstance(result, dict):
            return

        rows = []

        if self.method_name.lower() == "doolittle":
            details = result.get("details", {})

            if isinstance(details, dict):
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

            if rows:
                table.setColumnCount(2)
                table.setHorizontalHeaderLabels(
                    ["Calculation Step", "Values"]
                )
                table.setRowCount(len(rows))

                for row, (step, value) in enumerate(rows):
                    table.setItem(
                        row, 0, QTableWidgetItem(step)
                    )
                    table.setItem(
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

                table.setColumnCount(len(columns))
                table.setRowCount(len(iterations))
                table.setHorizontalHeaderLabels(
                    [str(key).replace("_", " ").title()
                     for key in columns]
                )

                for row, item in enumerate(iterations):
                    for col, key in enumerate(columns):
                        value = (
                            item.get(key, "")
                            if isinstance(item, dict)
                            else item if col == 0 else ""
                        )

                        if isinstance(value, float):
                            value = f"{value:.10g}"
                        elif isinstance(value, (list, tuple)):
                            value = json.dumps(
                                value, ensure_ascii=False
                            )

                        table.setItem(
                            row, col,
                            QTableWidgetItem(str(value))
                        )

        table.resizeColumnsToContents()

'''

updated = source[:start] + replacement + source[end:]

# Validate before writing.
compile(updated, str(path), "exec")
tree = ast.parse(updated)

dialog = next(
    node for node in tree.body
    if isinstance(node, ast.ClassDef)
    and node.name == "MethodDialog"
)

methods = [
    node.name for node in dialog.body
    if isinstance(node, ast.FunctionDef)
]

for name in ("display_result", "export_report", "clear_results"):
    if methods.count(name) != 1:
        raise RuntimeError(f"Invalid method count: {name}")

backup = path.with_name(
    f"method_dialog_backup_{datetime.now():%Y%m%d_%H%M%S}.py"
)

backup.write_text(source, encoding="utf-8")
path.write_text(updated, encoding="utf-8")

print("[PASS] Backup:", backup)
print("[PASS] display_result replaced.")
print("[PASS] PDF export method preserved.")
print("[PASS] Clear method preserved.")
print("[PASS] Syntax and AST validated.")
