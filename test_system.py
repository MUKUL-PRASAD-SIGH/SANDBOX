"""
Test script to verify the debugging sandbox system works correctly.
"""
import sys
from repair_controller import RepairController, RepairStatus


def test_case(name, code, expected_success=True):
    """Test a single case."""
    print(f"\n{'='*80}")
    print(f"Testing: {name}")
    print(f"{'='*80}")
    
    controller = RepairController(max_iterations=5, timeout=5)
    result = controller.repair(code)
    
    print(f"\nStatus: {result.status.value}")
    print(f"Success: {result.success}")
    print(f"Iterations: {result.total_iterations}")
    print(f"Message: {result.message}")
    
    if result.success == expected_success:
        print(f"✅ PASS: {name}")
        return True
    else:
        print(f"❌ FAIL: {name}")
        print("\nRepair log:")
        print(controller.get_repair_log(result))
        return False


def main():
    """Run all test cases."""
    print("="*80)
    print("AUTONOMOUS DEBUGGING SANDBOX - SYSTEM TEST")
    print("="*80)
    
    tests = [
        (
            "Recursion Error - Missing Base Case",
            """def factorial(n):
    return n * factorial(n - 1)

print(factorial(5))""",
            True  # Should be able to fix
        ),
        (
            "Index Error - Out of Bounds",
            """def get_last(arr):
    return arr[len(arr)]

arr = [1, 2, 3]
print(get_last(arr))""",
            True  # Should be able to fix
        ),
        (
            "Zero Division Error",
            """def divide(a, b):
    return a / b

print(divide(10, 0))""",
            True  # Should be able to fix
        ),
        (
            "Key Error",
            """data = {"name": "Alice"}
print(data["email"])""",
            True  # Should be able to fix
        ),
        (
            "Working Code (No Errors)",
            """def add(a, b):
    return a + b

print(add(2, 3))""",
            True  # Should succeed immediately
        ),
    ]
    
    passed = 0
    failed = 0
    
    for name, code, expected in tests:
        if test_case(name, code, expected):
            passed += 1
        else:
            failed += 1
    
    print(f"\n{'='*80}")
    print(f"TEST SUMMARY")
    print(f"{'='*80}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total: {passed + failed}")
    
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

