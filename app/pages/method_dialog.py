
import json
import traceback

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QGridLayout,
    QLineEdit, QSpinBox, QDoubleSpinBox,
    QTableWidget, QTableWidgetItem, QTextEdit,
    QGroupBox, QMessageBox, QHeaderView,
    QFileDialog, QSplitter, QScrollArea
)

from numerical_methods.solver import (
    doolittle,
    jacobi,
    gauss_seidel,
    bisection,
    newton_raphson,
    fixed_point,
    false_position,
)

from services.history_service import save_history
from services.report_service import export_pdf


class MethodDialog(QDialog):

    LINEAR_METHODS = ("Doolittle", "Jacobi", "Gauss-Seidel")
    BRACKET_METHODS = ("Bisection", "False Position")

    def __init__(self, method_name, parent=None):
        super().__init__(parent)

        self.method_name = method_name
        self.is_linear = method_name in self.LINEAR_METHODS
        self.last_result = None
        self.last_inputs = None

        self.setWindowTitle(
            f"{method_name} - Numerical Methods Studio"
        )

        self.resize(1050, 800)
        self.setMinimumSize(780, 620)

        self.setStyleSheet("""
            QDialog, QWidget#scrollContent {
                background-color: #F4F7FB;
                color: #172B4D;
            }

            QLabel {
                color: #172B4D;
                background-color: transparent;
            }

            QGroupBox {
                background-color: #FFFFFF;
                color: #1D4ED8;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                margin-top: 12px;
                padding: 14px;
                font-weight: 700;
            }

            QLineEdit, QSpinBox, QDoubleSpinBox,
            QComboBox {
                background-color: #FFFFFF;
                color: #172B4D;
                border: 1px solid #D7E0EC;
                border-radius: 7px;
                padding: 8px;
                min-height: 23px;
                selection-background-color: #2563EB;
                selection-color: #FFFFFF;
            }

            QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #172B4D;
                selection-background-color: #DBEAFE;
                selection-color: #172B4D;
                border: 1px solid #D7E0EC;
            }

            QTextEdit, QPlainTextEdit {
                background-color: #FFFFFF;
                color: #172B4D;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 10px;
            }

            QTableWidget, QTableView {
                background-color: #FFFFFF;
                alternate-background-color: #F4F7FB;
                color: #172B4D;
                gridline-color: #E2E8F0;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
            }

            QTableWidget::item {
                color: #172B4D;
                padding: 4px;
            }

            QTableWidget::item:selected {
                background-color: #DBEAFE;
                color: #172B4D;
            }

            QHeaderView::section {
                background-color: #EAF2FF;
                color: #172B4D;
                padding: 8px;
                border: none;
                font-weight: 700;
            }

            QPushButton {
                background-color: #EFF4FA;
                color: #172B4D;
                border: 1px solid #D7E0EC;
                border-radius: 8px;
                padding: 9px 14px;
                font-weight: 700;
            }

            QPushButton:hover {
                background-color: #E2ECF8;
                color: #172B4D;
            }

            QPushButton#solveButton {
                background-color: #2563EB;
                color: #FFFFFF;
                border: none;
            }

            QPushButton#solveButton:hover {
                background-color: #1D4ED8;
                color: #FFFFFF;
            }

            QPushButton#exportButton {
                background-color: #15803D;
                color: #FFFFFF;
                border: none;
            }

            QPushButton#exportButton:hover {
                background-color: #166534;
                color: #FFFFFF;
            }

            QScrollArea {
                background-color: #F4F7FB;
                border: none;
            }

            QScrollBar:vertical {
                background-color: #EDF2F7;
                width: 9px;
                margin: 2px;
            }

            QScrollBar::handle:vertical {
                background-color: #B8C7D9;
                border-radius: 4px;
                min-height: 35px;
            }

            QScrollBar::handle:vertical:hover {
                background-color: #6B91C0;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
                border: none;
            }
        """)

        self.build_ui()

    # =====================================================
    # UI
    # =====================================================

    def build_ui(self):

        dialog_layout = QVBoxLayout(self)
        dialog_layout.setContentsMargins(0, 0, 0, 0)
        dialog_layout.setSpacing(0)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QScrollArea.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )
        self.scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )

        self.scroll_content = QWidget()
        self.scroll_content.setObjectName("scrollContent")
        root = QVBoxLayout(self.scroll_content)
        root.setContentsMargins(24, 22, 24, 22)
        root.setSpacing(15)

        self.scroll_area.setWidget(self.scroll_content)
        dialog_layout.addWidget(self.scroll_area)

        title = QLabel(self.method_name)
        title.setStyleSheet(
            "font-size: 25px; font-weight: 800; color: #172B4D;"
        )
        root.addWidget(title)

        description = QLabel(
            "Enter your mathematical inputs and run the numerical algorithm."
        )
        description.setStyleSheet("color: #52637A;")
        description.setWordWrap(True)
        root.addWidget(description)

        if self.is_linear:
            self.build_linear_inputs(root)
        else:
            self.build_root_inputs(root)

        self.build_settings(root)
        self.build_actions(root)

        result_label = QLabel("CALCULATION RESULTS")
        result_label.setStyleSheet(
            "font-size: 15px; font-weight: 800; color: #2563EB;"
        )
        root.addWidget(result_label)

        self.result_output = QTextEdit()
        self.result_output.setReadOnly(True)
        self.result_output.setPlaceholderText(
            "Your numerical results will appear here..."
        )

        root.addWidget(self.result_output, 1)

        iteration_label = QLabel("ITERATION DETAILS")
        iteration_label.setStyleSheet(
            "font-size: 14px; font-weight: 800; color: #2563EB;"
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
        root.addWidget(self.iteration_table)

    # =====================================================
    # LINEAR SYSTEM INPUTS
    # =====================================================

    def build_linear_inputs(self, root):

        group = QGroupBox("Linear System: Ax = b")
        layout = QVBoxLayout(group)

        controls = QHBoxLayout()

        controls.addWidget(QLabel("Matrix Size:"))

        self.matrix_size = QSpinBox()
        self.matrix_size.setRange(2, 8)
        self.matrix_size.setValue(3)
        self.matrix_size.valueChanged.connect(
            self.populate_matrix
        )

        controls.addWidget(self.matrix_size)
        controls.addStretch()

        layout.addLayout(controls)

        self.matrix_table = QTableWidget(3, 4)

        self.matrix_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.matrix_table.verticalHeader().setVisible(True)

        layout.addWidget(self.matrix_table)

        self.populate_matrix()

        root.addWidget(group)

        if self.method_name != "Doolittle":

            initial_group = QGroupBox("Initial Guess")
            initial_layout = QHBoxLayout(initial_group)

            self.initial_guess = QLineEdit("0, 0, 0")
            self.initial_guess.setPlaceholderText(
                "Example: 0, 0, 0"
            )

            initial_layout.addWidget(QLabel("x0:"))
            initial_layout.addWidget(self.initial_guess)

            root.addWidget(initial_group)

    def populate_matrix(self, value=None):

        if not hasattr(self, "matrix_table"):
            return

        n = self.matrix_size.value()

        old_values = {}

        for row in range(self.matrix_table.rowCount()):
            for col in range(self.matrix_table.columnCount()):
                item = self.matrix_table.item(row, col)

                if item:
                    old_values[(row, col)] = item.text()

        self.matrix_table.setRowCount(n)
        self.matrix_table.setColumnCount(n + 1)

        headers = [f"x{i + 1}" for i in range(n)]
        headers.append("b")

        self.matrix_table.setHorizontalHeaderLabels(headers)

        for row in range(n):
            for col in range(n + 1):

                if (row, col) in old_values:
                    value_text = old_values[(row, col)]
                else:
                    value_text = "1" if row == col else "0"

                item = QTableWidgetItem(value_text)
                item.setTextAlignment(Qt.AlignCenter)

                self.matrix_table.setItem(row, col, item)

    def read_matrix(self):

        n = self.matrix_size.value()

        A = []
        b = []

        for row in range(n):

            current_row = []

            for col in range(n):

                item = self.matrix_table.item(row, col)

                if item is None or not item.text().strip():
                    raise ValueError(
                        f"Missing value at row {row + 1}, "
                        f"column {col + 1}."
                    )

                current_row.append(float(item.text()))

            rhs = self.matrix_table.item(row, n)

            if rhs is None or not rhs.text().strip():
                raise ValueError(
                    f"Missing right-hand-side value in row {row + 1}."
                )

            A.append(current_row)
            b.append(float(rhs.text()))

        return A, b

    # =====================================================
    # ROOT FINDING INPUTS
    # =====================================================

    # MATH_KEYBOARD_V1
    def insert_math_symbol(self, text):
        if text == "CLEAR":
            self.expression_input.clear()
            self.expression_input.setFocus()
            return

        if text == "BACKSPACE":
            self.expression_input.backspace()
            self.expression_input.setFocus()
            return

        self.expression_input.insert(text)
        self.expression_input.setFocus()

    def build_root_inputs(self, root):

        group = QGroupBox("Function Settings")
        layout = QGridLayout(group)

        self.expression_input = QLineEdit("x**2 - 2")
        self.expression_input.setPlaceholderText(
            "Example: x**2 - 2"
        )

        layout.addWidget(QLabel("f(x) or g(x):"), 0, 0)
        layout.addWidget(self.expression_input, 0, 1, 1, 3)

        keyboard = QGridLayout()
        keyboard.setSpacing(6)

        keys = [
            [('x', 'x'), ('x^2', '**2'), ('x^3', '**3'), ('^', '**'), ('sqrt', 'sqrt(')],
            [('sin', 'sin('), ('cos', 'cos('), ('tan', 'tan('), ('ln', 'log('), ('exp', 'exp(')],
            [('pi', 'pi'), ('e', 'e'), ('(', '('), (')', ')'), ('/', '/')],
            [('7', '7'), ('8', '8'), ('9', '9'), ('*', '*'), ('-', '-')],
            [('4', '4'), ('5', '5'), ('6', '6'), ('+', '+'), ('BS', 'BACKSPACE')],
            [('1', '1'), ('2', '2'), ('3', '3'), ('.', '.'), ('C', 'CLEAR')],
        ]

        for row, key_row in enumerate(keys):
            for col, (label, value) in enumerate(key_row):
                button = QPushButton(label)
                button.setMinimumHeight(34)
                button.setCursor(Qt.PointingHandCursor)
                button.clicked.connect(
                    lambda checked=False, v=value:
                    self.insert_math_symbol(v)
                )
                keyboard.addWidget(button, row, col)

        layout.addLayout(keyboard, 1, 0, 1, 4)

        if self.method_name in self.BRACKET_METHODS:

            self.a_input = QDoubleSpinBox()
            self.a_input.setRange(-1e9, 1e9)
            self.a_input.setDecimals(10)
            self.a_input.setValue(1.0)

            self.b_input = QDoubleSpinBox()
            self.b_input.setRange(-1e9, 1e9)
            self.b_input.setDecimals(10)
            self.b_input.setValue(2.0)

            layout.addWidget(QLabel("Lower Bound (a):"), 2, 0)
            layout.addWidget(self.a_input, 2, 1)

            layout.addWidget(QLabel("Upper Bound (b):"), 2, 2)
            layout.addWidget(self.b_input, 2, 3)

        else:

            self.x0_input = QDoubleSpinBox()
            self.x0_input.setRange(-1e9, 1e9)
            self.x0_input.setDecimals(10)
            self.x0_input.setValue(1.5)

            layout.addWidget(QLabel("Initial Guess (x0):"), 2, 0)
            layout.addWidget(self.x0_input, 2, 1)

            if self.method_name == "Fixed Point":
                note = QLabel("Enter g(x), where x = g(x).")
                note.setStyleSheet("color: #52637A;")
                layout.addWidget(note, 3, 0, 1, 4)

            elif self.method_name == "Newton-Raphson":
                note = QLabel(
                    "The derivative of f(x) is calculated automatically."
                )
                note.setStyleSheet("color: #52637A;")
                layout.addWidget(note, 3, 0, 1, 4)

        root.addWidget(group)

    # =====================================================
    # SOLVER SETTINGS
    # =====================================================

    def build_settings(self, root):

        group = QGroupBox("Solver Settings")
        layout = QGridLayout(group)

        self.tolerance_input = QLineEdit("0.000001")

        self.max_iterations_input = QSpinBox()
        self.max_iterations_input.setRange(1, 100000)
        self.max_iterations_input.setValue(100)

        layout.addWidget(QLabel("Tolerance:"), 0, 0)
        layout.addWidget(self.tolerance_input, 0, 1)

        layout.addWidget(QLabel("Maximum Iterations:"), 0, 2)
        layout.addWidget(self.max_iterations_input, 0, 3)

        root.addWidget(group)

    # =====================================================
    # ACTIONS
    # =====================================================

    def build_actions(self, root):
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

    def solve(self):

        try:

            tolerance = float(self.tolerance_input.text())
            max_iterations = self.max_iterations_input.value()

            if tolerance <= 0:
                raise ValueError(
                    "Tolerance must be greater than zero."
                )

            if not math_is_finite(tolerance):
                raise ValueError("Tolerance must be finite.")

            inputs = {
                "tolerance": tolerance,
                "max_iterations": max_iterations,
            }

            # ---------------------------------------------
            # LINEAR METHODS
            # ---------------------------------------------

            if self.is_linear:

                A, b = self.read_matrix()

                inputs["A"] = A
                inputs["b"] = b

                if self.method_name == "Doolittle":

                    result = doolittle(A, b)

                else:

                    initial = [
                        float(value.strip())
                        for value in self.initial_guess.text().split(",")
                        if value.strip()
                    ]

                    if len(initial) != len(b):
                        raise ValueError(
                            f"Initial guess must contain exactly "
                            f"{len(b)} values."
                        )

                    inputs["initial_guess"] = initial

                    if self.method_name == "Jacobi":

                        result = jacobi(
                            A, b,
                            x0=initial,
                            tol=tolerance,
                            max_iter=max_iterations
                        )

                    else:

                        result = gauss_seidel(
                            A, b,
                            x0=initial,
                            tol=tolerance,
                            max_iter=max_iterations
                        )

            # ---------------------------------------------
            # ROOT FINDING METHODS
            # ---------------------------------------------

            else:

                expression = self.expression_input.text().strip()

                if not expression:
                    raise ValueError(
                        "Please enter a mathematical expression."
                    )

                inputs["expression"] = expression

                if self.method_name in self.BRACKET_METHODS:

                    a = self.a_input.value()
                    b = self.b_input.value()

                    inputs["a"] = a
                    inputs["b"] = b

                    if self.method_name == "Bisection":

                        result = bisection(
                            expression,
                            a, b,
                            tol=tolerance,
                            max_iter=max_iterations
                        )

                    else:

                        result = false_position(
                            expression,
                            a, b,
                            tol=tolerance,
                            max_iter=max_iterations
                        )

                else:

                    x0 = self.x0_input.value()
                    inputs["x0"] = x0

                    if self.method_name == "Newton-Raphson":

                        result = newton_raphson(
                            expression,
                            x0,
                            tol=tolerance,
                            max_iter=max_iterations
                        )

                    elif self.method_name == "Fixed Point":

                        result = fixed_point(
                            expression,
                            x0,
                            tol=tolerance,
                            max_iter=max_iterations
                        )

                    else:
                        raise ValueError("Unknown numerical method.")

            self.last_result = result
            self.last_inputs = inputs

            self.display_result(result)

            try:
                save_history(
                    self.method_name,
                    inputs,
                    result
                )
            except Exception as history_error:
                QMessageBox.warning(
                    self,
                    "History Warning",
                    f"Calculation succeeded, but history could not be saved:\n"
                    f"{history_error}"
                )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Calculation Error",
                str(error)
            )

    # =====================================================
    # DISPLAY RESULT
    # =====================================================

    def display_result(self, result):
        """Display numerical results in a clear, human-friendly format."""

        self.result_output.clear()

        table = self.iteration_table
        table.clearContents()
        table.setRowCount(0)
        table.setColumnCount(0)

        labels = {
            "root": "Approximate Root",
            "solution": "Final Solution",
            "x": "Solution (x)",
            "root_approximation": "Approximate Root",
            "iterations": "Number of Iterations",
            "error": "Final Error",
            "final_error": "Final Error",
            "relative_error": "Relative Error",
            "absolute_error": "Absolute Error",
            "residual": "Residual",
            "converged": "Convergence Status",
            "message": "Explanation",
            "status": "Status",
            "details": "Additional Details",
            "tolerance": "Required Accuracy",
            "L": "Lower Triangular Matrix (L)",
            "U": "Upper Triangular Matrix (U)",
            "y": "Intermediate Solution (y)",
        }

        def friendly_value(value):
            if isinstance(value, float):
                return f"{value:.10g}"
            if isinstance(value, (list, tuple)):
                return ", ".join(friendly_value(v) for v in value)
            if isinstance(value, dict):
                return "; ".join(
                    f"{labels.get(str(k), str(k).replace('_', ' ').title())}: "
                    f"{friendly_value(v)}"
                    for k, v in value.items()
                )
            if isinstance(value, bool):
                return "Yes" if value else "No"
            return str(value)

        self.result_output.append("CALCULATION RESULTS")
        self.result_output.append("=" * 45)
        self.result_output.append(f"Method: {self.method_name}")
        self.result_output.append("")

        if not isinstance(result, dict):
            self.result_output.append("Result:")
            self.result_output.append(friendly_value(result))
            self.result_output.append("")
            self.result_output.append("Calculation completed.")
            return

        # Main result: show important information first.
        self.result_output.append("FINAL ANSWER")
        self.result_output.append("-" * 45)

        priority_keys = (
            "root", "root_approximation", "solution", "x",
            "converged", "status", "message"
        )

        displayed = set()

        for key in priority_keys:
            if key in result:
                label = labels.get(key, key.replace("_", " ").title())
                self.result_output.append(
                    f"{label}: {friendly_value(result[key])}"
                )
                displayed.add(key)

        # Show other simple values without exposing raw JSON.
        self.result_output.append("")
        self.result_output.append("CALCULATION SUMMARY")
        self.result_output.append("-" * 45)

        for key, value in result.items():
            if key in displayed or key in ("iterations", "details"):
                continue
            if isinstance(value, (dict, list, tuple)):
                continue

            label = labels.get(
                key, key.replace("_", " ").capitalize()
            )
            self.result_output.append(
                f"{label}: {friendly_value(value)}"
            )

        if "iterations" in result:
            iterations = result["iterations"]
            count = (
                len(iterations)
                if isinstance(iterations, list)
                else iterations
            )
            if isinstance(count, int):
                self.result_output.append(
                    f"Number of Iterations: {count}"
                )

        self.result_output.append("")
        self.result_output.append(
            "The calculation has finished. "
            "See the table below for calculation steps."
        )

        # Prepare iteration table.
        if self.method_name.lower() == "doolittle":
            details = result.get("details", {})
            rows = []

            if isinstance(details, dict):
                for matrix_name in ("L", "U"):
                    matrix = details.get(matrix_name, [])
                    if isinstance(matrix, list):
                        for index, values in enumerate(matrix):
                            rows.append((
                                f"{matrix_name} - Row {index + 1}",
                                friendly_value(values)
                            ))

                if "y" in details:
                    rows.append((
                        "Intermediate Solution (y)",
                        friendly_value(details["y"])
                    ))

                if "residual" in details:
                    rows.append((
                        "Final Residual",
                        friendly_value(details["residual"])
                    ))

            if rows:
                table.setColumnCount(2)
                table.setHorizontalHeaderLabels(
                    ["Calculation Step", "Result"]
                )
                table.setRowCount(len(rows))

                for row, (step, value) in enumerate(rows):
                    table.setItem(row, 0, QTableWidgetItem(step))
                    table.setItem(row, 1, QTableWidgetItem(value))

        else:
            iterations = result.get("iterations", [])

            if isinstance(iterations, list) and iterations:
                columns = []

                for item in iterations:
                    if isinstance(item, dict):
                        for key in item:
                            if key not in columns:
                                columns.append(key)

                if columns:
                    table.setColumnCount(len(columns))
                    table.setRowCount(len(iterations))

                    headers = [
                        labels.get(
                            str(key),
                            str(key).replace("_", " ").title()
                        )
                        for key in columns
                    ]
                    table.setHorizontalHeaderLabels(headers)

                    for row, item in enumerate(iterations):
                        for col, key in enumerate(columns):
                            value = (
                                item.get(key, "")
                                if isinstance(item, dict)
                                else ""
                            )
                            table.setItem(
                                row, col,
                                QTableWidgetItem(friendly_value(value))
                            )

        table.resizeColumnsToContents()
        table.horizontalHeader().setStretchLastSection(True)

    # EXPORT PDF
    # =====================================================

    def export_report(self):

        if self.last_result is None:
            QMessageBox.information(
                self,
                "No Results",
                "Run a calculation before exporting a report."
            )
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Calculation Report",
            f"{self.method_name.replace(' ', '_')}_report.pdf",
            "PDF Files (*.pdf)"
        )

        if not path:
            return

        try:

            export_pdf(
                self.method_name,
                self.last_inputs,
                self.last_result,
                path
            )

            QMessageBox.information(
                self,
                "Export Successful",
                f"PDF report saved successfully:\n{path}"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "PDF Export Error",
                str(error)
            )

    # =====================================================
    # RESET
    # =====================================================

    def reset_inputs(self):

        self.clear_results()

        if self.is_linear:

            self.populate_matrix()

            if self.method_name != "Doolittle":

                n = self.matrix_size.value()

                self.initial_guess.setText(
                    ", ".join(["0"] * n)
                )

        else:

            self.expression_input.setText("x**2 - 2")

            if self.method_name in self.BRACKET_METHODS:

                self.a_input.setValue(1)
                self.b_input.setValue(2)

            else:

                self.x0_input.setValue(1.5)

        self.tolerance_input.setText("0.000001")
        self.max_iterations_input.setValue(100)

    # =====================================================
    # CLEAR
    # =====================================================

    def clear_results(self):

        self.result_output.clear()

        if hasattr(self, "iteration_table"):
            self.iteration_table.clearContents()
            self.iteration_table.setRowCount(0)
            self.iteration_table.setColumnCount(0)

        self.last_result = None
        self.last_inputs = None


def math_is_finite(value):
    import math
    return math.isfinite(value)
