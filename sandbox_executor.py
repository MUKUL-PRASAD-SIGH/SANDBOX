"""
Sandbox Executor Module
Handles safe execution of user code with resource limits and signal capture.
"""
import subprocess
import sys
import os
import tempfile
import time
from typing import Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

# resource module is Unix-only, import conditionally
if sys.platform != "win32":
    import resource
    import signal
else:
    resource = None
    signal = None


class ExecutionStatus(Enum):
    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"
    MEMORY_LIMIT = "memory_limit"
    RUNTIME_ERROR = "runtime_error"


@dataclass
class ExecutionResult:
    """Result of code execution in sandbox."""
    status: ExecutionStatus
    stdout: str
    stderr: str
    return_code: int
    execution_time: float
    error_type: Optional[str] = None
    error_message: Optional[str] = None
    stack_trace: Optional[str] = None
    output: Optional[str] = None


class SandboxExecutor:
    """Executes code in a secure sandbox with resource limits."""
    
    def __init__(
        self,
        timeout: int = 5,
        memory_limit_mb: int = 256,
        language: str = "python"
    ):
        self.timeout = timeout
        self.memory_limit_mb = memory_limit_mb
        self.language = language
        
    def _set_memory_limit(self):
        """Set memory limit for the process."""
        if sys.platform != "win32" and resource is not None:
            # Memory limit in bytes
            memory_limit_bytes = self.memory_limit_mb * 1024 * 1024
            resource.setrlimit(
                resource.RLIMIT_AS,
                (memory_limit_bytes, memory_limit_bytes)
            )
    
    def _create_temp_file(self, code: str, suffix: str = ".py") -> str:
        """Create a temporary file with the code."""
        fd, path = tempfile.mkstemp(suffix=suffix, text=True)
        try:
            with os.fdopen(fd, 'w') as f:
                f.write(code)
            return path
        except Exception:
            os.close(fd)
            raise
    
    def _parse_error(self, stderr: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
        """Parse error information from stderr."""
        if not stderr:
            return None, None, None
        
        lines = stderr.strip().split('\n')
        error_type = None
        error_message = None
        stack_trace = None
        
        # Look for Python error patterns
        for i, line in enumerate(lines):
            if line.startswith('Traceback'):
                stack_trace = '\n'.join(lines[i:])
                # Find the error type and message - look for the last line that's not a File line
                # The error is typically the last non-empty line that doesn't start with File or spaces
                for j in range(len(lines) - 1, i - 1, -1):
                    current_line = lines[j].strip()
                    if current_line and not current_line.startswith('File') and ':' in current_line:
                        # Check if it looks like an error (contains Error, Exception, etc.)
                        if any(keyword in current_line for keyword in ['Error', 'Exception', 'Warning']):
                            parts = current_line.split(':', 1)
                            if len(parts) == 2:
                                error_type = parts[0].strip()
                                error_message = parts[1].strip()
                            else:
                                # Sometimes error type is the whole line
                                error_type = current_line
                                error_message = ""
                            break
                # If we didn't find it going backwards, try forward search
                if not error_type:
                    for j in range(i, len(lines)):
                        current_line = lines[j].strip()
                        if current_line and not current_line.startswith('File') and ':' in current_line:
                            if any(keyword in current_line for keyword in ['Error', 'Exception']):
                                parts = current_line.split(':', 1)
                                if len(parts) == 2:
                                    error_type = parts[0].strip()
                                    error_message = parts[1].strip()
                                break
                break
            elif 'Error:' in line or 'Exception:' in line:
                parts = line.split(':', 1)
                if len(parts) == 2:
                    error_type = parts[0].strip()
                    error_message = parts[1].strip()
        
        return error_type, error_message, stack_trace
    
    def execute(self, code: str, input_data: Optional[str] = None) -> ExecutionResult:
        """
        Execute code in sandbox and return results.
        
        Args:
            code: Source code to execute
            input_data: Optional input to pipe to stdin
            
        Returns:
            ExecutionResult with status, outputs, and error information
        """
        temp_file = None
        start_time = time.time()
        
        try:
            # Create temporary file
            temp_file = self._create_temp_file(code)
            
            # Prepare command based on language
            if self.language == "python":
                cmd = [sys.executable, temp_file]
            else:
                raise ValueError(f"Unsupported language: {self.language}")
            
            # Execute with timeout
            try:
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE if input_data else None,
                    text=True,
                    preexec_fn=self._set_memory_limit if sys.platform != "win32" else None
                )
                
                if input_data:
                    stdout, stderr = process.communicate(input=input_data, timeout=self.timeout)
                else:
                    stdout, stderr = process.communicate(timeout=self.timeout)
                
                return_code = process.returncode
                execution_time = time.time() - start_time
                
                # Parse errors
                error_type, error_message, stack_trace = self._parse_error(stderr)
                
                if return_code == 0:
                    status = ExecutionStatus.SUCCESS
                else:
                    status = ExecutionStatus.RUNTIME_ERROR
                
                return ExecutionResult(
                    status=status,
                    stdout=stdout or "",
                    stderr=stderr or "",
                    return_code=return_code,
                    execution_time=execution_time,
                    error_type=error_type,
                    error_message=error_message,
                    stack_trace=stack_trace,
                    output=stdout.strip() if stdout else None
                )
                
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                return ExecutionResult(
                    status=ExecutionStatus.TIMEOUT,
                    stdout="",
                    stderr=f"Execution timed out after {self.timeout} seconds",
                    return_code=-1,
                    execution_time=self.timeout,
                    error_message="Timeout"
                )
            except MemoryError:
                return ExecutionResult(
                    status=ExecutionStatus.MEMORY_LIMIT,
                    stdout="",
                    stderr="Memory limit exceeded",
                    return_code=-1,
                    execution_time=time.time() - start_time,
                    error_message="Memory limit exceeded"
                )
                
        except Exception as e:
            return ExecutionResult(
                status=ExecutionStatus.ERROR,
                stdout="",
                stderr=str(e),
                return_code=-1,
                execution_time=time.time() - start_time,
                error_message=str(e)
            )
        finally:
            # Cleanup
            if temp_file and os.path.exists(temp_file):
                try:
                    os.unlink(temp_file)
                except:
                    pass

