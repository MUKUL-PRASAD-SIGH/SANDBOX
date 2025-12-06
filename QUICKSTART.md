# Quick Start Guide

## Installation

```bash
pip install -r requirements.txt
```

## Basic Usage

### 1. Repair a Python file via CLI

```bash
python main.py examples/recursion_error.py
```

### 2. Save repaired code to a file

```bash
python main.py examples/binary_search_bug.py --output fixed_code.py
```

### 3. Get detailed repair log

```bash
python main.py examples/index_error.py --log repair_log.txt
```

### 4. Start API server

```bash
python main.py server
```

Then visit `http://localhost:8000/docs` for interactive API documentation.

### 5. Test the system

```bash
python test_system.py
```

## Example: Repairing Recursion Error

**Original code** (`examples/recursion_error.py`):
```python
def factorial(n):
    # Missing base case!
    return n * factorial(n - 1)

print(factorial(5))
```

**Run repair**:
```bash
python main.py examples/recursion_error.py
```

**Expected output**: System will detect the recursion error, add a base case, and produce working code.

## Example: Using the API

```bash
curl -X POST "http://localhost:8000/repair" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def factorial(n):\n    return n * factorial(n - 1)\n\nprint(factorial(5))",
    "max_iterations": 5
  }'
```

## Configuration Options

- `--max-iterations`: Maximum repair attempts (default: 5)
- `--timeout`: Execution timeout in seconds (default: 5)
- `--memory-limit`: Memory limit in MB (default: 256)
- `--output`: Save repaired code to file
- `--log`: Save detailed repair log to file
- `--input`: Provide input file for code execution

## Troubleshooting

**Issue**: Memory limit not enforced on Windows
- **Solution**: This is a platform limitation. The system will still work, but memory limits may not be strictly enforced.

**Issue**: Patch generation fails for complex errors
- **Solution**: The system uses rule-based patching. For complex cases, you may need to manually review and adjust the generated patches.

**Issue**: API server won't start
- **Solution**: Make sure port 8000 is available, or modify the port in `main.py`.

## Next Steps

1. Try repairing different example files in `examples/`
2. Test with your own buggy code
3. Explore the API endpoints at `/docs`
4. Review repair logs to understand the reasoning process

