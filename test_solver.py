
import numpy as np

from numerical_methods.solver import (
    doolittle,
    jacobi,
    gauss_seidel,
    bisection,
    newton_raphson,
    fixed_point,
    false_position,
)

A = [[4, 1], [2, 3]]
b = [1, 2]

tests = [
    ("Doolittle", lambda: doolittle(A, b)),
    ("Jacobi", lambda: jacobi(A, b, tol=1e-8)),
    ("Gauss-Seidel", lambda: gauss_seidel(A, b, tol=1e-8)),
    ("Bisection", lambda: bisection("x**2 - 2", 1, 2)),
    ("Newton-Raphson", lambda: newton_raphson("x**2 - 2", 1.5)),
    ("Fixed Point", lambda: fixed_point("(x + 2/x)/2", 1.5)),
    ("False Position", lambda: false_position("x**2 - 2", 1, 2)),
]

for name, operation in tests:
    try:
        result = operation()

        print(f"\n{name}")
        print("-" * 45)
        print("Solution:", result["solution"])
        print("Converged:", result["converged"])
        print("Iterations:", result["iteration_count"])
        print("Message:", result["message"])

        if not result["converged"]:
            raise RuntimeError(f"{name} did not converge.")

    except Exception as error:
        print(f"\nFAILED: {name}")
        print(error)
        raise

print("\nALL SEVEN METHODS PASSED!")
