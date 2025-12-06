"""
Error Analyzer Module
Analyzes execution results and extracts structured error information.
"""
from typing import Dict, List, Optional
from dataclasses import dataclass
from sandbox_executor import ExecutionResult, ExecutionStatus
import re


@dataclass
class ErrorAnalysis:
    """Structured analysis of an error."""
    error_type: str
    error_message: str
    location: Optional[str] = None  # File and line number
    context: Optional[str] = None  # Surrounding code context
    likely_cause: Optional[str] = None
    suggested_fixes: List[str] = None
    
    def __post_init__(self):
        if self.suggested_fixes is None:
            self.suggested_fixes = []


class ErrorAnalyzer:
    """Analyzes execution errors and extracts structured information."""
    
    # Common error patterns and their fixes
    ERROR_PATTERNS = {
        'IndexError': {
            'patterns': [
                r'list index out of range',
                r'string index out of range',
            ],
            'causes': [
                'Accessing index beyond list/string length',
                'Off-by-one error in loop bounds',
                'Empty list/string access'
            ],
            'fixes': [
                'Check list/string length before indexing',
                'Verify loop bounds (0-indexed vs 1-indexed)',
                'Add bounds checking'
            ]
        },
        'KeyError': {
            'patterns': [
                r'key.*not found',
            ],
            'causes': [
                'Accessing non-existent dictionary key',
                'Missing key initialization'
            ],
            'fixes': [
                'Use dict.get() with default value',
                'Check key existence with "in" operator',
                'Initialize missing keys'
            ]
        },
        'NameError': {
            'patterns': [
                r"name '.*' is not defined",
            ],
            'causes': [
                'Variable used before definition',
                'Typo in variable name',
                'Scope issue'
            ],
            'fixes': [
                'Define variable before use',
                'Check variable name spelling',
                'Verify variable scope'
            ]
        },
        'TypeError': {
            'patterns': [
                r'unsupported operand type',
                r'can\'t multiply sequence',
                r'object is not callable',
            ],
            'causes': [
                'Type mismatch in operations',
                'Calling non-function as function',
                'Wrong argument types'
            ],
            'fixes': [
                'Convert types explicitly (int(), str(), etc.)',
                'Check variable types before operations',
                'Verify function definitions'
            ]
        },
        'ValueError': {
            'patterns': [
                r'invalid literal',
                r'could not convert',
            ],
            'causes': [
                'Invalid value conversion',
                'Wrong format for operation'
            ],
            'fixes': [
                'Validate input format',
                'Use try-except for conversions',
                'Check value ranges'
            ]
        },
        'RecursionError': {
            'patterns': [
                r'maximum recursion depth exceeded',
                r'recursion depth exceeded',
            ],
            'causes': [
                'Missing or incorrect base case',
                'Recursive call doesn\'t converge',
                'Infinite recursion'
            ],
            'fixes': [
                'Add or fix base case condition',
                'Ensure recursive call approaches base case',
                'Convert to iterative solution if needed'
            ]
        },
        'ZeroDivisionError': {
            'patterns': [
                r'division by zero',
            ],
            'causes': [
                'Dividing by zero',
                'Denominator becomes zero unexpectedly'
            ],
            'fixes': [
                'Check denominator before division',
                'Add conditional check for zero',
                'Use try-except block'
            ]
        },
        'AttributeError': {
            'patterns': [
                r"'.*' object has no attribute '.*'",
            ],
            'causes': [
                'Accessing non-existent attribute',
                'Typo in attribute name'
            ],
            'fixes': [
                'Check attribute name spelling',
                'Verify object type',
                'Use hasattr() to check existence'
            ]
        }
    }
    
    def analyze(self, result: ExecutionResult) -> Optional[ErrorAnalysis]:
        """
        Analyze execution result and extract structured error information.
        
        Args:
            result: ExecutionResult from sandbox
            
        Returns:
            ErrorAnalysis if error found, None otherwise
        """
        if result.status == ExecutionStatus.SUCCESS:
            return None
        
        error_type = result.error_type or "UnknownError"
        error_message = result.error_message or result.stderr
        
        # Extract location from stack trace
        location = self._extract_location(result.stack_trace)
        
        # Find matching error pattern
        likely_cause = None
        suggested_fixes = []
        
        if error_type in self.ERROR_PATTERNS:
            pattern_info = self.ERROR_PATTERNS[error_type]
            
            # Check if error message matches any pattern
            for pattern in pattern_info['patterns']:
                if re.search(pattern, error_message, re.IGNORECASE):
                    likely_cause = pattern_info['causes'][0] if pattern_info['causes'] else None
                    suggested_fixes = pattern_info['fixes'].copy()
                    break
            
            # If no pattern match, use defaults
            if not suggested_fixes:
                likely_cause = pattern_info['causes'][0] if pattern_info['causes'] else None
                suggested_fixes = pattern_info['fixes'].copy()
        
        # Extract context from stack trace
        context = self._extract_context(result.stack_trace)
        
        return ErrorAnalysis(
            error_type=error_type,
            error_message=error_message,
            location=location,
            context=context,
            likely_cause=likely_cause,
            suggested_fixes=suggested_fixes
        )
    
    def _extract_location(self, stack_trace: Optional[str]) -> Optional[str]:
        """Extract file and line number from stack trace."""
        if not stack_trace:
            return None
        
        # Look for "File ... line ..." pattern
        match = re.search(r'File\s+["\']?([^"\']+)["\']?,\s+line\s+(\d+)', stack_trace)
        if match:
            return f"{match.group(1)}:{match.group(2)}"
        
        return None
    
    def _extract_context(self, stack_trace: Optional[str]) -> Optional[str]:
        """Extract relevant context from stack trace."""
        if not stack_trace:
            return None
        
        # Get last few lines of stack trace for context
        lines = stack_trace.split('\n')
        # Return last 5 lines as context
        return '\n'.join(lines[-5:]) if len(lines) > 5 else stack_trace

