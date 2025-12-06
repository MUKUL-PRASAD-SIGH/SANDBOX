"""
Example: ZeroDivisionError
"""
def divide(a, b):
    return a / b  # No check for b == 0

# Test
if __name__ == "__main__":
    print(divide(10, 2))
    print(divide(10, 0))  # This will cause error

