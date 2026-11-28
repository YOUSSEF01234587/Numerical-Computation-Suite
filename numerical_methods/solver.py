
import math
import numpy as np
import sympy as sp


class NumericalMethodsError(Exception):
    """Raised when a numerical method cannot proceed safely."""


def _validate_tolerance(tol, max_iter):
    tol = float(tol)
    max_iter = int(max_iter)

    if not math.isfinite(tol) or tol <= 0:
        raise NumericalMethodsError("Tolerance must be a positive finite number.")

    if max_iter < 1:
        raise NumericalMethodsError("Maximum iterations must be at least 1.")

    return tol, max_iter


def _validate_vector(values, name="Vector"):
    try:
        array = np.asarray(values, dtype=float)
    except (TypeError, ValueError):
        raise NumericalMethodsError(f"{name} must contain valid numbers.")

    if array.ndim != 1 or not np.all(np.isfinite(array)):
        raise NumericalMethodsError(f"{name} must be a finite one-dimensional array.")

    return array


def _validate_system(A, b):
    try:
        A = np.asarray(A, dtype=float)
        b = np.asarray(b, dtype=float)
    except (TypeError, ValueError):
        raise NumericalMethodsError("Matrix and vector must contain valid numbers.")

    if A.ndim != 2 or A.shape[0] != A.shape[1]:
        raise NumericalMethodsError("A must be a square matrix.")

    if b.ndim != 1 or len(b) != len(A):
        raise NumericalMethodsError("Vector b must match the matrix dimensions.")

    if not np.all(np.isfinite(A)) or not np.all(np.isfinite(b)):
        raise NumericalMethodsError("Inputs must contain finite numbers.")

    if np.linalg.matrix_rank(A) < len(A):
        raise NumericalMethodsError("The coefficient matrix is singular.")

    return A, b


def _expression_function(expression):
    try:
        x = sp.Symbol("x")
        expr = sp.sympify(
            str(expression),
            locals={
                "x": x,
                "sin": sp.sin,
                "cos": sp.cos,
                "tan": sp.tan,
                "exp": sp.exp,
                "log": sp.log,
                "sqrt": sp.sqrt,
                "pi": sp.pi,
                "e": sp.E,
            },
        )

        if expr.free_symbols - {x}:
            raise NumericalMethodsError("Only the variable x is allowed.")

        function = sp.lambdify(x, expr, modules=["numpy"])
        derivative = sp.lambdify(x, sp.diff(expr, x), modules=["numpy"])

        def evaluate(func, value):
            try:
                result = float(func(value))
            except (ValueError, TypeError, OverflowError, ZeroDivisionError):
                raise NumericalMethodsError(
                    f"Function cannot be evaluated at x = {value}."
                )

            if not math.isfinite(result):
                raise NumericalMethodsError(
                    f"Function produced an invalid value at x = {value}."
                )

            return result

        return (
            lambda value: evaluate(function, value),
            lambda value: evaluate(derivative, value),
            str(expr),
        )

    except NumericalMethodsError:
        raise
    except Exception as exc:
        raise NumericalMethodsError(
            f"Invalid mathematical expression: {exc}"
        )


def _make_result(method, solution, iterations, converged, message, **details):
    return {
        "method": method,
        "solution": solution,
        "iterations": iterations,
        "iteration_count": len(iterations),
        "converged": converged,
        "message": message,
        "details": details,
    }


# ============================================================
# 1. DOOLITTLE LU DECOMPOSITION
# ============================================================

def doolittle(A, b):
    A, b = _validate_system(A, b)
    n = len(b)

    L = np.zeros((n, n), dtype=float)
    U = np.zeros((n, n), dtype=float)

    for i in range(n):
        L[i, i] = 1.0

        for j in range(i, n):
            U[i, j] = A[i, j] - sum(
                L[i, k] * U[k, j] for k in range(i)
            )

        if abs(U[i, i]) < 1e-14:
            raise NumericalMethodsError(
                "Zero pivot encountered. Doolittle without pivoting cannot proceed."
            )

        for j in range(i + 1, n):
            L[j, i] = (
                A[j, i] - sum(L[j, k] * U[k, i] for k in range(i))
            ) / U[i, i]

    # Forward substitution: Ly = b
    y = np.zeros(n)

    for i in range(n):
        y[i] = (b[i] - np.dot(L[i, :i], y[:i])) / L[i, i]

    # Backward substitution: Ux = y
    x = np.zeros(n)

    for i in range(n - 1, -1, -1):
        x[i] = (
            y[i] - np.dot(U[i, i + 1:], x[i + 1:])
        ) / U[i, i]

    residual = float(np.linalg.norm(A @ x - b, ord=np.inf))

    return _make_result(
        "Doolittle LU Decomposition",
        x.tolist(),
        [],
        True,
        "LU decomposition completed successfully.",
        L=L.tolist(),
        U=U.tolist(),
        y=y.tolist(),
        residual=residual,
    )


# ============================================================
# 2. JACOBI ITERATIVE METHOD
# ============================================================

def jacobi(A, b, x0=None, tol=1e-6, max_iter=100):
    A, b = _validate_system(A, b)
    tol, max_iter = _validate_tolerance(tol, max_iter)

    n = len(b)

    if np.any(np.abs(np.diag(A)) < 1e-14):
        raise NumericalMethodsError("All diagonal elements must be non-zero.")

    x = np.zeros(n) if x0 is None else _validate_vector(x0, "Initial guess")

    if len(x) != n:
        raise NumericalMethodsError("Initial guess size must match the system.")

    history = []

    for iteration in range(1, max_iter + 1):
        x_new = np.zeros(n)

        for i in range(n):
            sum_other = np.dot(A[i, :], x) - A[i, i] * x[i]
            x_new[i] = (b[i] - sum_other) / A[i, i]

        error = float(np.linalg.norm(x_new - x, ord=np.inf))
        residual = float(np.linalg.norm(A @ x_new - b, ord=np.inf))

        history.append({
            "iteration": iteration,
            "values": x_new.tolist(),
            "error": error,
            "residual": residual,
        })

        x = x_new

        if error <= tol:
            return _make_result(
                "Jacobi Method",
                x.tolist(),
                history,
                True,
                "Convergence achieved.",
                residual=residual,
                tolerance=tol,
            )

    return _make_result(
        "Jacobi Method",
        x.tolist(),
        history,
        False,
        "Maximum iterations reached before convergence.",
        residual=float(np.linalg.norm(A @ x - b, ord=np.inf)),
        tolerance=tol,
    )


# ============================================================
# 3. GAUSS-SEIDEL ITERATIVE METHOD
# ============================================================

def gauss_seidel(A, b, x0=None, tol=1e-6, max_iter=100):
    A, b = _validate_system(A, b)
    tol, max_iter = _validate_tolerance(tol, max_iter)

    n = len(b)

    if np.any(np.abs(np.diag(A)) < 1e-14):
        raise NumericalMethodsError("All diagonal elements must be non-zero.")

    x = np.zeros(n) if x0 is None else _validate_vector(x0, "Initial guess")

    if len(x) != n:
        raise NumericalMethodsError("Initial guess size must match the system.")

    history = []

    for iteration in range(1, max_iter + 1):
        old_x = x.copy()

        for i in range(n):
            sum_left = np.dot(A[i, :i], x[:i])
            sum_right = np.dot(A[i, i + 1:], old_x[i + 1:])

            x[i] = (b[i] - sum_left - sum_right) / A[i, i]

        error = float(np.linalg.norm(x - old_x, ord=np.inf))
        residual = float(np.linalg.norm(A @ x - b, ord=np.inf))

        history.append({
            "iteration": iteration,
            "values": x.tolist(),
            "error": error,
            "residual": residual,
        })

        if error <= tol:
            return _make_result(
                "Gauss-Seidel Method",
                x.tolist(),
                history,
                True,
                "Convergence achieved.",
                residual=residual,
                tolerance=tol,
            )

    return _make_result(
        "Gauss-Seidel Method",
        x.tolist(),
        history,
        False,
        "Maximum iterations reached before convergence.",
        residual=float(np.linalg.norm(A @ x - b, ord=np.inf)),
        tolerance=tol,
    )


# ============================================================
# 4. BISECTION METHOD
# ============================================================

def bisection(expression, a, b, tol=1e-6, max_iter=100):
    f, _, expr = _expression_function(expression)
    tol, max_iter = _validate_tolerance(tol, max_iter)

    a, b = float(a), float(b)

    if not math.isfinite(a) or not math.isfinite(b) or a >= b:
        raise NumericalMethodsError("Require finite endpoints with a < b.")

    fa, fb = f(a), f(b)

    if abs(fa) <= tol:
        return _make_result("Bisection Method", a, [], True,
                            "Left endpoint is already a root.", expression=expr)

    if abs(fb) <= tol:
        return _make_result("Bisection Method", b, [], True,
                            "Right endpoint is already a root.", expression=expr)

    if fa * fb > 0:
        raise NumericalMethodsError(
            "f(a) and f(b) must have opposite signs."
        )

    history = []

    for iteration in range(1, max_iter + 1):
        c = (a + b) / 2
        fc = f(c)

        error = abs(b - a) / 2

        history.append({
            "iteration": iteration,
            "a": a,
            "b": b,
            "c": c,
            "f_c": fc,
            "error": error,
        })

        if abs(fc) <= tol or error <= tol:
            return _make_result(
                "Bisection Method",
                c,
                history,
                True,
                "Root found successfully.",
                expression=expr,
                function_value=fc,
                tolerance=tol,
            )

        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc

    return _make_result(
        "Bisection Method",
        c,
        history,
        False,
        "Maximum iterations reached.",
        expression=expr,
        function_value=fc,
        tolerance=tol,
    )


# ============================================================
# 5. NEWTON-RAPHSON METHOD
# ============================================================

def newton_raphson(expression, x0, tol=1e-6, max_iter=100):
    f, df, expr = _expression_function(expression)
    tol, max_iter = _validate_tolerance(tol, max_iter)

    x = float(x0)

    if not math.isfinite(x):
        raise NumericalMethodsError("Initial guess must be finite.")

    history = []

    for iteration in range(1, max_iter + 1):
        fx = f(x)
        dfx = df(x)

        if abs(dfx) < 1e-14:
            raise NumericalMethodsError(
                f"Derivative is zero or too small at x = {x}."
            )

        x_new = x - fx / dfx

        error = abs(x_new - x)
        f_new = f(x_new)

        history.append({
            "iteration": iteration,
            "x": x,
            "f_x": fx,
            "derivative": dfx,
            "x_new": x_new,
            "error": error,
        })

        x = x_new

        if error <= tol or abs(f_new) <= tol:
            return _make_result(
                "Newton-Raphson Method",
                x,
                history,
                True,
                "Convergence achieved.",
                expression=expr,
                function_value=f_new,
                tolerance=tol,
            )

    return _make_result(
        "Newton-Raphson Method",
        x,
        history,
        False,
        "Maximum iterations reached.",
        expression=expr,
        function_value=f(x),
        tolerance=tol,
    )


# ============================================================
# 6. FIXED POINT ITERATION
# ============================================================

def fixed_point(g_expression, x0, tol=1e-6, max_iter=100):
    g, _, expr = _expression_function(g_expression)
    tol, max_iter = _validate_tolerance(tol, max_iter)

    x = float(x0)

    if not math.isfinite(x):
        raise NumericalMethodsError("Initial guess must be finite.")

    history = []

    for iteration in range(1, max_iter + 1):
        x_new = g(x)
        error = abs(x_new - x)

        history.append({
            "iteration": iteration,
            "x": x,
            "g_x": x_new,
            "error": error,
        })

        x = x_new

        if error <= tol:
            return _make_result(
                "Fixed Point Iteration",
                x,
                history,
                True,
                "Convergence achieved.",
                g_expression=expr,
                tolerance=tol,
            )

    return _make_result(
        "Fixed Point Iteration",
        x,
        history,
        False,
        "Maximum iterations reached.",
        g_expression=expr,
        tolerance=tol,
    )


# ============================================================
# 7. FALSE POSITION (REGULA FALSI)
# ============================================================

def false_position(expression, a, b, tol=1e-6, max_iter=100):
    f, _, expr = _expression_function(expression)
    tol, max_iter = _validate_tolerance(tol, max_iter)

    a, b = float(a), float(b)

    if not math.isfinite(a) or not math.isfinite(b) or a >= b:
        raise NumericalMethodsError("Require finite endpoints with a < b.")

    fa, fb = f(a), f(b)

    if abs(fa) <= tol:
        return _make_result("False Position Method", a, [], True,
                            "Left endpoint is already a root.", expression=expr)

    if abs(fb) <= tol:
        return _make_result("False Position Method", b, [], True,
                            "Right endpoint is already a root.", expression=expr)

    if fa * fb > 0:
        raise NumericalMethodsError(
            "f(a) and f(b) must have opposite signs."
        )

    history = []
    previous_c = None

    for iteration in range(1, max_iter + 1):
        denominator = fb - fa

        if abs(denominator) < 1e-14:
            raise NumericalMethodsError(
                "False Position denominator is zero or too small."
            )

        c = (a * fb - b * fa) / denominator
        fc = f(c)

        error = (
            abs(c - previous_c)
            if previous_c is not None
            else abs(b - a)
        )

        history.append({
            "iteration": iteration,
            "a": a,
            "b": b,
            "c": c,
            "f_c": fc,
            "error": error,
        })

        if abs(fc) <= tol or (
            previous_c is not None and error <= tol
        ):
            return _make_result(
                "False Position Method",
                c,
                history,
                True,
                "Root found successfully.",
                expression=expr,
                function_value=fc,
                tolerance=tol,
            )

        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc

        previous_c = c

    return _make_result(
        "False Position Method",
        c,
        history,
        False,
        "Maximum iterations reached.",
        expression=expr,
        function_value=fc,
        tolerance=tol,
    )
