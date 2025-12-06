"""
Example: KeyError - accessing non-existent dictionary key
"""
def get_value(data, key):
    return data[key]  # Should use .get() or check existence

# Test
if __name__ == "__main__":
    data = {"name": "Alice", "age": 30}
    print(get_value(data, "name"))
    print(get_value(data, "email"))  # This will cause error

