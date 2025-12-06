"""
Example: Recursion without base case
"""
def factorial(n):
    # Missing base case!
    return n * factorial(n - 1)

# Test
if __name__ == "__main__":
    print(factorial(5))

