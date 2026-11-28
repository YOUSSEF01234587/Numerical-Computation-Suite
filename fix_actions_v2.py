from pathlib import Path
import ast

path = Path("app/pages/method_dialog.py")
source = path.read_text(encoding="utf-8")
lines = source.splitlines(keepends=True)

tree = ast.parse(source)

class_node = next(
    node for node in tree.body
    if isinstance(node, ast.ClassDef) and node.name == "MethodDialog"
)

methods = {
    node.name: node
    for node in class_node.body
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
}

if "build_actions" not in methods:
    raise RuntimeError("build_actions was not found.")

start = methods["build_actions"].lineno - 1

next_methods = [
    node.lineno - 1
    for node in class_node.body
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    and node.lineno - 1 > start
]

end = min(next_methods) if next_methods else len(lines)

replacement = '''    def build_actions(self, root):
        actions = QHBoxLayout()

        buttons = [
            ("RUN CALCULATION", self.solve, "solveButton"),
            ("LOAD EXAMPLE", self.load_example, None),
            ("RESET", self.reset_inputs, None),
            ("EXPORT PDF", self.export_report, "exportButton"),
            ("COPY RESULT", self.copy_result, None),
            ("CLEAR RESULTS", self.clear_results, None),
            ("CLOSE", self.close, None),
        ]

        for title, callback, object_name in buttons:
            button = QPushButton(title)
            if object_name:
                button.setObjectName(object_name)
            button.clicked.connect(callback)
            actions.addWidget(button)

        root.addLayout(actions)

    def load_example(self):
        if self.is_linear:
            self.matrix_size.setValue(3)

            example = [
                [10, -1, 2, 6],
                [-1, 11, -1, 25],
                [2, -1, 10, -11],
            ]

            for row in range(3):
                for col in range(4):
                    self.matrix_table.setItem(
                        row, col,
                        QTableWidgetItem(str(example[row][col]))
                    )

            if self.method_name != "Doolittle":
                self.initial_guess.setText("0, 0, 0")

        else:
            if self.method_name == "Fixed Point":
                self.expression_input.setText("(x + 2/x) / 2")
            else:
                self.expression_input.setText("x**2 - 2")

            if self.method_name in self.BRACKET_METHODS:
                self.a_input.setValue(1)
                self.b_input.setValue(2)
            else:
                self.x0_input.setValue(1.5)

        self.tolerance_input.setText("0.000001")
        self.max_iterations_input.setValue(100)
        self.clear_results()

    def copy_result(self):
        if self.last_result is None:
            QMessageBox.information(
                self, "No Results",
                "Run a calculation first."
            )
            return

        self.result_output.selectAll()
        self.result_output.copy()
        cursor = self.result_output.textCursor()
        cursor.clearSelection()
        self.result_output.setTextCursor(cursor)

        QMessageBox.information(
            self, "Copied", "Results copied to clipboard."
        )

'''

updated_lines = lines[:start] + [replacement] + lines[end:]
updated = "".join(updated_lines)

# Verify syntax before saving.
compile(updated, str(path), "exec")

# Ensure all methods exist and no duplicate definitions were introduced.
check_tree = ast.parse(updated)
check_class = next(
    node for node in check_tree.body
    if isinstance(node, ast.ClassDef) and node.name == "MethodDialog"
)
names = [
    node.name for node in check_class.body
    if isinstance(node, ast.FunctionDef)
]

for required in ("build_actions", "load_example", "copy_result", "solve"):
    if names.count(required) != 1:
        raise RuntimeError(f"Invalid method count: {required}")

path.write_text(updated, encoding="utf-8")
print("SUCCESS: Actions updated and syntax verified.")
