from pathlib import Path
import sys
import math

from PySide6.QtWidgets import QApplication, QMessageBox
from app.pages.method_dialog import MethodDialog

app = QApplication.instance() or QApplication(sys.argv)

# Prevent popup dialogs from blocking automated tests.
QMessageBox.warning = lambda *args: QMessageBox.Ok
QMessageBox.information = lambda *args: QMessageBox.Ok

A = [[4.0, 1.0], [2.0, 3.0]]
b = [9.0, 13.0]

tests = [
    ("Doolittle", [1.4, 3.4], 2e-5),
    ("Jacobi", [1.4, 3.4], 1e-4),
    ("Gauss-Seidel", [1.4, 3.4], 1e-4),
    ("Bisection", [math.sqrt(2)], 2e-5),
    ("Newton-Raphson", [math.sqrt(2)], 2e-5),
    ("Fixed Point", [math.sqrt(2)], 2e-5),
    ("False Position", [math.sqrt(2)], 2e-5),
]

output_dir = Path("reports/Full_Test")
output_dir.mkdir(parents=True, exist_ok=True)

passed = []
failed = []

print("\n========== FULL APPLICATION TEST ==========\n")

for method, expected, tolerance in tests:
    dialog = None

    try:
        dialog = MethodDialog(method)

        dialog.tolerance_input.setText("0.000001")
        dialog.max_iterations_input.setValue(200)

        if method in ("Doolittle", "Jacobi", "Gauss-Seidel"):
            dialog.matrix_size.setValue(2)

            for r in range(2):
                for c in range(2):
                    dialog.matrix_table.setItem(
                        r, c, __import__(
                            "PySide6.QtWidgets",
                            fromlist=["QTableWidgetItem"]
                        ).QTableWidgetItem(str(A[r][c]))
                    )

                dialog.matrix_table.setItem(
                    r, 2, __import__(
                        "PySide6.QtWidgets",
                        fromlist=["QTableWidgetItem"]
                    ).QTableWidgetItem(str(b[r]))
                )

            if method != "Doolittle":
                dialog.initial_guess.setText("0, 0")

        else:
            dialog.expression_input.setText(
                "(x + 2/x) / 2"
                if method == "Fixed Point"
                else "x**2 - 2"
            )

            if method in ("Bisection", "False Position"):
                dialog.a_input.setValue(1.0)
                dialog.b_input.setValue(2.0)
            else:
                dialog.x0_input.setValue(1.5)

        # Run through the actual GUI calculation workflow.
        dialog.solve()

        result = dialog.last_result

        assert isinstance(result, dict), "No result returned"
        assert result.get("converged") is True, result.get("message")
        actual_solution = result["solution"]

        actual_values = (
            list(actual_solution)
            if isinstance(actual_solution, (list, tuple))
            else [actual_solution]
        )

        expected_values = (
            list(expected)
            if isinstance(expected, (list, tuple))
            else [expected]
        )

        assert len(actual_values) == len(expected_values)

        for actual, target in zip(actual_values, expected_values):
            assert abs(float(actual) - float(target)) < tolerance, (
                f"Wrong solution: {actual}, expected {target}"
            )

        assert dialog.last_inputs is not None
        assert dialog.iteration_table.rowCount() > 0

        if method == "Doolittle":
            assert len(result["details"]["L"]) == 2
            assert len(result["details"]["U"]) == 2
            assert dialog.iteration_table.rowCount() == 6

        # Export the actual GUI result.
        pdf_path = output_dir / f"{method.replace(' ', '_')}.pdf"

        from services.report_service import export_pdf

        export_pdf(
            method,
            dialog.last_inputs,
            result,
            pdf_path
        )

        assert pdf_path.exists()
        assert pdf_path.stat().st_size > 1000

        # Test clear functionality.
        dialog.clear_results()

        assert dialog.last_result is None
        assert dialog.last_inputs is None
        assert dialog.iteration_table.rowCount() == 0

        print(
            f"[PASS] {method:16} "
            f"Solution={result['solution']} "
            f"PDF={pdf_path.stat().st_size} bytes"
        )

        passed.append(method)

    except Exception as exc:
        print(f"[FAIL] {method}: {type(exc).__name__}: {exc}")
        failed.append((method, str(exc)))

    finally:
        if dialog is not None:
            dialog.close()

print("\n========== FINAL SUMMARY ==========")
print("Passed:", len(passed), "/", len(tests))
print("Failed:", len(failed), "/", len(tests))

if failed:
    for method, error in failed:
        print("[FAILED]", method, "=>", error)

else:
    print("\n[SUCCESS] ALL SEVEN METHODS PASSED")
    print("[SUCCESS] GUI WORKFLOW PASSED")
    print("[SUCCESS] PDF EXPORT PASSED")
    print("[SUCCESS] CLEAR RESULTS PASSED")

print("\nPDF directory:", output_dir.resolve())

if failed:
    sys.exit(1)
