# Local AI-Supervised Autonomous Debugging Sandbox

A fully local, AI-supervised autonomous debugging system that accepts user-written code, executes it in a secure sandbox, analyzes errors, and automatically generates patches to repair the code.

## Features

- ✅ **Safe Sandbox Execution**: Runs code in isolated environment with time/memory limits
- ✅ **Error Analysis**: Captures and analyzes runtime errors, stack traces, and outputs
- ✅ **Automatic Patch Generation**: Generates structured patches based on error analysis
- ✅ **Autonomous Repair Loop**: Iteratively repairs code (Run → Observe → Patch → Apply → Run)
- ✅ **Multiple Error Types**: Handles IndexError, KeyError, NameError, RecursionError, ZeroDivisionError, TypeError, and more
- ✅ **REST API**: FastAPI-based REST endpoints for programmatic access
- ✅ **CLI Interface**: Command-line tool for direct usage
- ✅ **Detailed Logging**: Comprehensive repair logs with reasoning at each step

## Architecture

```
┌─────────────┐
│  User Code  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│ SandboxExecutor │  ← Executes code safely
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ ErrorAnalyzer   │  ← Analyzes errors
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ PatchGenerator  │  ← Generates fixes
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ PatchApplier    │  ← Applies patches
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ RepairController│  ← Orchestrates loop
└─────────────────┘
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Sandbox
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Command-Line Interface

Repair a Python file:
```bash
python main.py examples/binary_search_bug.py
```

With options:
```bash
python main.py examples/recursion_error.py \
    --max-iterations 5 \
    --timeout 10 \
    --output repaired_code.py \
    --log repair_log.txt
```

### REST API

Start the API server:
```bash
python main.py server
```

The API will be available at `http://localhost:8000`

#### Repair Endpoint

**POST** `/repair`

Request body:
```json
{
  "code": "def factorial(n):\n    return n * factorial(n - 1)\n\nprint(factorial(5))",
  "max_iterations": 5,
  "timeout": 5,
  "memory_limit_mb": 256,
  "language": "python"
}
```

Response:
```json
{
  "status": "success",
  "success": true,
  "message": "Repair successful after 2 iteration(s)",
  "total_iterations": 2,
  "original_code": "...",
  "final_code": "...",
  "iterations": [...],
  "repair_log": "..."
}
```

#### API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.

## Example Test Cases

The `examples/` directory contains several test cases:

- `binary_search_bug.py` - Off-by-one error in binary search
- `recursion_error.py` - Missing base case in recursion
- `index_error.py` - Index out of bounds error
- `zero_division.py` - Division by zero error
- `key_error.py` - Dictionary key error

Run repair on any example:
```bash
python main.py examples/binary_search_bug.py
```

## Supported Error Types

The system can automatically repair:

- **IndexError**: Array/list index out of range
- **KeyError**: Dictionary key not found
- **NameError**: Undefined variable
- **RecursionError**: Maximum recursion depth exceeded
- **ZeroDivisionError**: Division by zero
- **TypeError**: Type mismatch errors
- **ValueError**: Invalid value conversions
- **AttributeError**: Missing object attributes

## How It Works

1. **Execution**: Code is executed in a sandboxed subprocess with resource limits
2. **Error Capture**: All errors, stack traces, and outputs are captured
3. **Error Analysis**: Errors are analyzed to extract type, message, location, and context
4. **Patch Generation**: Based on error type and analysis, patches are generated
5. **Patch Application**: Patches are applied to create a new version of the code
6. **Iteration**: Process repeats until success or max iterations reached
7. **Reporting**: Detailed logs show reasoning at each step

## Configuration

Default settings can be modified in `RepairController`:

- `max_iterations`: Maximum repair attempts (default: 5)
- `timeout`: Execution timeout in seconds (default: 5)
- `memory_limit_mb`: Memory limit in MB (default: 256)
- `language`: Programming language (default: "python")

## Project Structure

```
.
├── main.py                 # API and CLI interface
├── sandbox_executor.py     # Safe code execution
├── error_analyzer.py       # Error analysis and parsing
├── patch_generator.py      # Patch generation logic
├── patch_applier.py        # Patch application
├── repair_controller.py    # Main repair loop orchestrator
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── examples/              # Example test cases
    ├── binary_search_bug.py
    ├── recursion_error.py
    ├── index_error.py
    ├── zero_division.py
    └── key_error.py
```

## Limitations

- Currently supports Python only (extensible to other languages)
- Patch generation uses rule-based approach (can be enhanced with local LLM)
- Some complex errors may require manual intervention
- Windows memory limits may not be enforced (platform limitation)

## Future Enhancements

- Support for multiple programming languages (JavaScript, Java, etc.)
- Integration with local LLM for more sophisticated patch generation
- AST-based code analysis for better understanding
- Test-driven repair (repair based on test failures)
- Multi-file project support

## License

This project is part of the DevForge competition.

## Contributing

This is a competition project. For access and contributions, contact the repository maintainers.

