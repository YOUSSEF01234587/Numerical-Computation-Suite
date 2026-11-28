from pathlib import Path
import re

path = Path("app/pages/method_dialog.py")
source = path.read_text(encoding="utf-8")

replacement = '''    def build_actions(self, root):

        actions = QHBoxLayout()

        solve_button = QPushButton("RUN CALCULATION")
        solve_button.setObjectName("solveButton")
        solve_button.clicked.connect(self.solve)

        example_button = QPushButton("LOAD EXAMPLE")
        example_button.clicked.connect(self.load_example)

        reset_button = QPushButton("RESET")
        reset_button.clicked.connect(self.reset_inputs)

        export_button = QPushButton("EXPORT PDF")
        export_button.setObjectName("exportButton")
        export_button.clicked.connect(self.export_report)

        clear_button = QPushButton("CLEAR RESULTS")
        clear_button.clicked.connect(self.clear_results)

        copy_button = QPushButton("COPY RESULT")
        copy_button.clicked.connect(self.copy_result)

        close_button = QPushButton("CLOSE")
        close_button.clicked.connect(self.close)

        for button in (
            solve_button,
            example_button,
            reset_button,
            export_button,
            clear_button,
            copy_button,
            close_button
        ):
            actions.addWidget(button)

        root.addLayout(actions)

    def load_example(self):

        if self.is_linear:

            n = 3
            self.matrix_size.setValue(n)

            example = [
                [10, -1, 2, 6],
                [-1, 11, -1, 25],
                [2, -1, 10, -11]
            ]

            for row in range(n):
                for col in range(n + 1):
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

pattern = r'    def build_actions\\(self, root\\):.*?(?=    # =+\\s*\\n    # SOLVE)'

updated, count = re.subn(
    pattern,
    lambda match: replacement + "\\n",
    source,
    count=1,
    flags=re.S
)

if count != 1:
    raise RuntimeError("Could not safely replace build_actions.")

compile(updated, str(path), "exec")
path.write_text(updated, encoding="utf-8")

print("Actions updated successfully.")
