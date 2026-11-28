from pathlib import Path

path = Path("test_all_methods.py")
source = path.read_text(encoding="utf-8")

old = '''        assert len(result["solution"]) == len(expected)

        for actual, target in zip(result["solution"], expected):
            assert abs(actual - target) < tolerance, (
                f"Wrong solution: {actual}, expected {target}"
            )
'''

new = '''        actual_solution = result["solution"]

        # Linear systems return a list; root methods return a scalar.
        if isinstance(actual_solution, (list, tuple)):
            actual_values = list(actual_solution)
        else:
            actual_values = [actual_solution]

        if isinstance(expected, (list, tuple)):
            expected_values = list(expected)
        else:
            expected_values = [expected]

        assert len(actual_values) == len(expected_values), (
            f"Wrong solution dimensions: {actual_values}"
        )

        for actual, target in zip(actual_values, expected_values):
            assert abs(float(actual) - float(target)) < tolerance, (
                f"Wrong solution: {actual}, expected {target}"
            )
'''

if source.count(old) != 1:
    raise RuntimeError("Could not uniquely locate the solution assertion.")

source = source.replace(old, new)

compile(source, str(path), "exec")
path.write_text(source, encoding="utf-8")

print("[PASS] Scalar and vector solution validation fixed.")
print("[PASS] Test script syntax validated.")
