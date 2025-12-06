# System Architecture

## Overview

The Local AI-Supervised Autonomous Debugging Sandbox is a fully local system that automatically repairs broken code through an iterative process of execution, error analysis, patch generation, and re-execution.

## Core Components

### 1. Sandbox Executor (`sandbox_executor.py`)

**Purpose**: Safely executes user code with resource limits.

**Key Features**:
- Isolated subprocess execution
- Timeout enforcement
- Memory limit (Unix/Linux)
- Error capture (stdout, stderr, return codes)
- Error parsing (extracts error types, messages, stack traces)

**Classes**:
- `SandboxExecutor`: Main executor class
- `ExecutionResult`: Data structure for execution results
- `ExecutionStatus`: Enum for execution states

### 2. Error Analyzer (`error_analyzer.py`)

**Purpose**: Analyzes execution errors and extracts structured information.

**Key Features**:
- Pattern matching for common error types
- Error classification
- Context extraction from stack traces
- Suggested fixes generation

**Classes**:
- `ErrorAnalyzer`: Main analyzer class
- `ErrorAnalysis`: Structured error information

**Supported Error Types**:
- IndexError
- KeyError
- NameError
- TypeError
- ValueError
- RecursionError
- ZeroDivisionError
- AttributeError

### 3. Patch Generator (`patch_generator.py`)

**Purpose**: Generates code patches to fix identified errors.

**Key Features**:
- Rule-based patch generation
- AST-based code analysis (for recursion)
- Pattern matching for common bugs
- Unified diff generation

**Classes**:
- `PatchGenerator`: Main generator class
- `Patch`: Data structure for patches

**Patch Types**:
- `replace`: Replace existing code
- `insert`: Insert new code
- `delete`: Delete code

### 4. Patch Applier (`patch_applier.py`)

**Purpose**: Applies generated patches to source code.

**Key Features**:
- Line-by-line patch application
- Unified diff support
- Index management during patching

**Classes**:
- `PatchApplier`: Main applier class

### 5. Repair Controller (`repair_controller.py`)

**Purpose**: Orchestrates the autonomous repair loop.

**Key Features**:
- Iterative repair process
- Loop control (max iterations)
- Result aggregation
- Detailed logging

**Classes**:
- `RepairController`: Main controller class
- `RepairResult`: Final repair result
- `IterationResult`: Single iteration result
- `RepairStatus`: Enum for repair states

**Repair Loop**:
```
1. Execute code → ExecutionResult
2. Analyze errors → ErrorAnalysis
3. Generate patches → List[Patch]
4. Apply patches → Patched code
5. Repeat until success or max iterations
```

### 6. Main Interface (`main.py`)

**Purpose**: Provides API and CLI interfaces.

**Key Features**:
- FastAPI REST endpoints
- Command-line interface
- Request/response handling
- Log generation

**Endpoints**:
- `POST /repair`: Main repair endpoint
- `GET /`: API information
- `GET /health`: Health check

## Data Flow

```
User Code
    ↓
SandboxExecutor.execute()
    ↓
ExecutionResult
    ↓
ErrorAnalyzer.analyze()
    ↓
ErrorAnalysis
    ↓
PatchGenerator.generate_patch()
    ↓
List[Patch]
    ↓
PatchApplier.apply_patches()
    ↓
Patched Code
    ↓
[Loop back to execution if needed]
    ↓
RepairResult
```

## Error Handling Strategy

1. **Execution Errors**: Captured and parsed
2. **Analysis Failures**: Graceful degradation
3. **Patch Generation Failures**: Returns empty patch list
4. **Patch Application Failures**: Handled by controller
5. **Max Iterations**: Returns best attempt with explanation

## Extension Points

### Adding New Error Types

1. Add pattern to `ErrorAnalyzer.ERROR_PATTERNS`
2. Implement fixer method in `PatchGenerator`
3. Add case to `PatchGenerator.generate_patch()`

### Adding New Languages

1. Extend `SandboxExecutor` to support new language
2. Add language-specific error parsers
3. Update patch generators for language syntax

### Enhancing Patch Generation

- Integrate local LLM (Ollama, llama.cpp, etc.)
- Use AST-based transformations
- Implement test-driven repair
- Add semantic code analysis

## Security Considerations

- Code execution in isolated subprocess
- Resource limits (time, memory)
- No network access from sandbox
- Temporary file cleanup
- Input validation

## Performance Considerations

- Efficient subprocess management
- Minimal AST parsing overhead
- Cached error patterns
- Early termination on success

## Limitations

1. **Windows Memory Limits**: Not strictly enforced (platform limitation)
2. **Language Support**: Currently Python only
3. **Patch Quality**: Rule-based, may miss complex fixes
4. **Multi-file Projects**: Not supported (single file only)

## Future Enhancements

1. **Local LLM Integration**: For more sophisticated patches
2. **Multi-language Support**: JavaScript, Java, etc.
3. **Test-driven Repair**: Use test cases to guide repair
4. **AST-based Analysis**: Deeper code understanding
5. **Incremental Repair**: Apply minimal changes
6. **Learning System**: Improve from past repairs

