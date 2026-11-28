from pathlib import Path
import ast

path = Path("app/pages/method_dialog.py")
source = path.read_text(encoding="utf-8")

# 1. Add Iterations table to UI
old_ui = '''        root.addWidget(self.result_output, 1)'''

new_ui = '''        root.addWidget(self.result_output, 1)

        iteration_label = QLabel("ITERATION DETAILS")
        iteration_label.setStyleSheet(
            "font-size: 14px; font-weight: 800; color: #38BDF8;"
        )
        root.addWidget(iteration_label)

        self.iteration_table = QTableWidget()
        self.iteration_table.setEditTriggers(
            QTableWidget.NoEditTriggers
        )
        self.iteration_table.setAlternatingRowColors(True)
        self.iteration_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeToContents
        )
        self.iteration_table.setMaximumHeight(220)
        self.iteration_table.setMinimumHeight(80)
        root.addWidget(self.iteration_table)'''

if source.count(old_ui) != 1:
    raise RuntimeError("UI insertion point is not unique. No changes saved.")

updated = source.replace(old_ui, new_ui, 1)

# 2. Add iteration rendering after result display
old_display = '''        self.result_output.append(
            "\\n" + "=" * 65
            + "\\nCalculation completed."
        )'''

new_display = '''        self.result_output.append(
            "\\n" + "=" * 65
            + "\\nCalculation completed."
        )

        self.iteration_table.clearContents()
        self.iteration_table.setRowCount(0)
        self.iteration_table.setColumnCount(0)

        iterations = (
            result.get("iterations", [])
            if isinstance(result, dict)
            else []
        )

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

                    self.iteration_table.setItem(
                        row, col,
                        QTableWidgetItem(str(value))
                    )

            self.iteration_table.resizeColumnsToContents()'''

if updated.count(old_display) != 1:
    raise RuntimeError("Display insertion point is not unique. No changes saved.")

updated = updated.replace(old_display, new_display, 1)

# 3. Update clear_results
old_clear = '''        self.result_output.clear()
        self.last_result = None
        self.last_inputs = None'''

new_clear = '''        self.result_output.clear()

        if hasattr(self, "iteration_table"):
            self.iteration_table.clearContents()
            self.iteration_table.setRowCount(0)
            self.iteration_table.setColumnCount(0)

        self.last_result = None
        self.last_inputs = None'''

if updated.count(old_clear) != 1:
    raise RuntimeError("Clear insertion point is not unique. No changes saved.")

updated = updated.replace(old_clear, new_clear, 1)

# 4. Validate syntax and class structure
compile(updated, str(path), "exec")
tree = ast.parse(updated)

dialog = next(
    node for node in tree.body
    if isinstance(node, ast.ClassDef) and node.name == "MethodDialog"
)

methods = [
    node.name for node in dialog.body
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
]

for required in ("build_ui", "display_result", "clear_results"):
    if methods.count(required) != 1:
        raise RuntimeError(f"Invalid method definition: {required}")

# 5. Save only after successful validation
path.write_text(updated, encoding="utf-8")

print("[PASS] Iteration table added.")
print("[PASS] Dynamic iteration columns added.")
print("[PASS] Clear results updated.")
print("[PASS] Python syntax validated.")
print("[SUCCESS] UI update completed.")
