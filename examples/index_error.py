"""
Example: IndexError - accessing out of bounds
"""
def get_last_element(arr):
    return arr[len(arr)]  # Bug: should be len(arr) - 1

# Test
if __name__ == "__main__":
    arr = [1, 2, 3, 4, 5]
    print(get_last_element(arr))

