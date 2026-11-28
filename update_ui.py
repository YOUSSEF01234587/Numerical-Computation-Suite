from pathlib import Path
import re

path = Path("app/pages/method_dialog.py")
source = path.read_text(encoding="utf-8")

# 1. Add iterations table to the UI
old = '        root.addWidget(self.result_output, 1)'
new = '''        root.addWidget(self.result_output, 1)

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
        self.iteration_table.setMinimumHeight(150)
        root.addWidget(self.iteration_table)'''

if old not in source:
    raise RuntimeError("Could not find result_output insertion point.")

source = source.replace(old, new, 1)

# 2. Replace action buttons
pattern = r'    def build_actions\(self, root\):.*?(?=    # ={5,}\\s*\\n    # SOLVE)'

replacement = '''    def build_actions(self, root):

        actions = QHBoxLayout()

        example_button = QPushButton("LOAD EXAMPLE")
        example_button.setObjectName("secondaryButton")
        example_button.clicked.connect(self.load_example)

        solve_button = QPushButton("RUN CALCULATION")
        solve_button.setObjectName("solveButton")
        solve_button.clicked.connect(self.solve)

        reset_button = QPushButton("RESET")
        reset_button.clicked.connect(self.reset_inputs)

        copy_button = QPushButton("COPY RESULT")
        copy_button.setObjectName("secondaryButton")
        copy_button.clicked.connect(self.copy_result)

        export_button = QPushButton("EXPORT PDF")
        export_button.setObjectName("exportButton")
        export_button.clicked.connect(self.export_report)

        clear_button = QPushButton("CLEAR RESULTS")
        clear_button.clicked.connect(self.clear_results)

        close_button = QPushButton("CLOSE")
        close_button.clicked.connect(self.close)

        actions.addWidget(example_button)
        actions.addWidget(solve_button)
        actions.addWidget(reset_button)
        actions.addWidget(copy_button)
        actions.addWidget(export_button)
        actions.addWidget(clear_button)
        actions.addStretch()
        actions.addWidget(close_button)

        root.addLayout(actions)

    def load_example(self):

        if self.is_linear:

            examples = {
                "Doolittle": (
                    [[4, 1, 1], [2, 5, 2], [1, 2, 4]],
                    [6, 9, 7]
                ),
                "Jacobi": (
                    [[10, 1, 1], [2, 10, 1], [2, 2, 10]],
                    [12, 13, 14]
                ),
                "Gauss-Seidel": (
                    [[10, 1, 1], [2, 10, 1], [2, 2, 10]],
                    [12, 13, 14]
                ),
            }

            A, b = examples[self.method_name]

            self.matrix_size.setValue(3)

            for row in range(3):
                for col in range(3):
                    self.matrix_table.setItem(
                        row, col,
                        QTableWidgetItem(str(A[row][col]))
                    )

                self.matrix_table.setItem(
                    row, 3,
                    QTableWidgetItem(str(b[row]))
                )

            if self.method_name != "Doolittle":
                self.initial_guess.setText("0, 0, 0")

        else:

            if self.method_name == "Fixed Point":
                self.expression_input.setText("(x + 2/x) / 2")
                self.x0_input.setValue(1.5)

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
                self,
                "No Results",
                "Run a calculation first."
            )
            return

        self.result_output.selectAll()
        self.result_output.copy()
        cursor = self.result_output.textCursor()
        cursor.clearSelection()
        self.result_output.setTextCursor(cursor)

        QMessageBox.information(
            self,
            "Copied",
            "Results copied to clipboard."
        )

'''

source, count = re.subn(pattern, replacement, source, count=1, flags=re.S)

if count != 1:
    raise RuntimeError("Could not replace build_actions safely.")

# 3. Replace result display
pattern = r'    def display_result\(self, result\):.*?(?=    # ={5,}\\s*\\n    # EXPORT PDF)'

replacement = '''    def display_result(self, result):

        self.result_output.clear()
        self.iteration_table.clear()

        if not isinstance(result, dict):
            self.result_output.setPlainText(str(result))
            return

        solution = result.get("solution", "N/A")
        converged = result.get("converged", False)
        message = result.get("message", "")
        iterations = result.get("iterations", [])
        iteration_count = result.get(
            "iteration_count", len(iterations)
        )
        details = result.get("details", {})

        self.result_output.append("=" * 55)
        self.result_output.append(
            f"  {self.method_name.upper()} - RESULTS"
        )
        self.result_output.append("=" * 55)

        self.result_output.append(
            f"\\nFINAL SOLUTION:\\n{json.dumps(solution, indent=2)}"
        )

        self.result_output.append(
            f"\\nSTATUS: {'CONVERGED' if converged else 'NOT CONVERGED'}"
        )

        self.result_output.append(
            f"ITERATIONS: {iteration_count}"
        )

        self.result_output.append(
            f"\\nMESSAGE:\\n{message}"
        )

        if details:
            self.result_output.append("\\nADDITIONAL DETAILS:")
            for key, value in details.items():
                self.result_output.append(
                    f"{key.replace('_', ' ').title()}: {value}"
                )

        self.result_output.append("\\n" + "=" * 55)

        if iterations:
            columns = []
            for iteration in iterations:
                for key in iteration:
                    if key not in columns:
                        columns.append(key)

            self.iteration_table.setColumnCount(len(columns))
            self.iteration_table.setRowCount(len(iterations))
            self.iteration_table.setHorizontalHeaderLabels(columns)

            for row, iteration in enumerate(iterations):
                for col, key in enumerate(columns):
                    value = iteration.get(key, "")
                    if isinstance(value, float):
                        value = f"{value:.10g}"

                    self.iteration_table.setItem(
                        row, col,
                        QTableWidgetItem(str(value))
                    )

            self.iteration_table.resizeColumnsToContents()
        else:
            self.iteration_table.setRowCount(0)
            self.iteration_table.setColumnCount(0)

'''

source, count = re.subn(pattern, replacement, source, count=1, flags=re.S)

if count != 1:
    raise RuntimeError("Could not replace display_result safely.")

# 4. Improve clear_results
old = '''        self.result_output.clear()
        self.last_result = None
        self.last_inputs = None'''

new = '''        self.result_output.clear()

        if hasattr(self, "iteration_table"):
            self.iteration_table.clear()
            self.iteration_table.setRowCount(0)
            self.iteration_table.setColumnCount(0)

        self.last_result = None
        self.last_inputs = None'''

if old not in source:
    raise RuntimeError("Could not find clear_results.")

source = source.replace(old, new, 1)

# Save only after all replacements succeeded
path.write_text(source, encoding="utf-8")

print("UI improvements applied successfully.")
print("Backup:", str(next(Path(".").glob("backup_before_ui_*"))))
