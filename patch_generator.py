"""
Patch Generator Module
Generates structured patches to fix code errors.
"""
from typing import List, Optional, Tuple
from dataclasses import dataclass
from error_analyzer import ErrorAnalysis
import ast
import difflib
import re


@dataclass
class Patch:
    """Represents a code patch."""
    line_number: int
    old_code: str
    new_code: str
    description: str
    patch_type: str  # 'replace', 'insert', 'delete'


class PatchGenerator:
    """Generates patches to fix code errors."""
    
    def __init__(self):
        self.patches = []
    
    def generate_patch(
        self,
        code: str,
        error_analysis: ErrorAnalysis
    ) -> List[Patch]:
        """
        Generate patches based on error analysis.
        
        Args:
            code: Original source code
            error_analysis: Analyzed error information
            
        Returns:
            List of Patch objects
        """
        patches = []
        lines = code.split('\n')
        error_type = error_analysis.error_type
        
        # Extract line number from location if available
        target_line = None
        if error_analysis.location:
            match = re.search(r':(\d+)$', error_analysis.location)
            if match:
                target_line = int(match.group(1)) - 1  # Convert to 0-indexed
        
        # Generate patches based on error type
        if error_type == 'IndexError':
            patches.extend(self._fix_index_error(code, lines, target_line, error_analysis))
        elif error_type == 'KeyError':
            patches.extend(self._fix_key_error(code, lines, target_line, error_analysis))
        elif error_type == 'NameError':
            patches.extend(self._fix_name_error(code, lines, target_line, error_analysis))
        elif error_type == 'RecursionError':
            patches.extend(self._fix_recursion_error(code, lines, target_line, error_analysis))
        elif error_type == 'ZeroDivisionError':
            patches.extend(self._fix_zero_division(code, lines, target_line, error_analysis))
        elif error_type == 'TypeError':
            patches.extend(self._fix_type_error(code, lines, target_line, error_analysis))
        else:
            # Generic fix attempt
            patches.extend(self._generic_fix(code, lines, target_line, error_analysis))
        
        return patches
    
    def _fix_index_error(
        self,
        code: str,
        lines: List[str],
        target_line: Optional[int],
        error: ErrorAnalysis
    ) -> List[Patch]:
        """Fix IndexError by adding bounds checking."""
        patches = []
        
        if target_line is not None and target_line < len(lines):
            line = lines[target_line]
            
            # Look for array/list indexing patterns
            index_pattern = r'(\w+)\[([^\]]+)\]'
            matches = re.finditer(index_pattern, line)
            
            for match in matches:
                var_name = match.group(1)
                index_expr = match.group(2)
                
                # Generate bounds check before the line
                check_code = f"if {index_expr} >= len({var_name}):\n    raise IndexError('Index out of range')"
                
                patches.append(Patch(
                    line_number=target_line,
                    old_code=line,
                    new_code=f"{check_code}\n{line}",
                    description=f"Add bounds check for {var_name}[{index_expr}]",
                    patch_type='insert'
                ))
        
        return patches
    
    def _fix_key_error(
        self,
        code: str,
        lines: List[str],
        target_line: Optional[int],
        error: ErrorAnalysis
    ) -> List[Patch]:
        """Fix KeyError by using .get() or checking key existence."""
        patches = []
        
        if target_line is not None and target_line < len(lines):
            line = lines[target_line]
            
            # Look for dict[key] patterns
            dict_pattern = r'(\w+)\[([^\]]+)\]'
            matches = re.finditer(dict_pattern, line)
            
            for match in matches:
                var_name = match.group(1)
                key_expr = match.group(2)
                
                # Replace dict[key] with dict.get(key, default)
                new_line = line.replace(
                    f"{var_name}[{key_expr}]",
                    f"{var_name}.get({key_expr}, None)"
                )
                
                if new_line != line:
                    patches.append(Patch(
                        line_number=target_line,
                        old_code=line,
                        new_code=new_line,
                        description=f"Use .get() for safe dictionary access",
                        patch_type='replace'
                    ))
        
        return patches
    
    def _fix_name_error(
        self,
        code: str,
        lines: List[str],
        target_line: Optional[int],
        error: ErrorAnalysis
    ) -> List[Patch]:
        """Fix NameError by finding undefined variable."""
        patches = []
        
        # Extract variable name from error message
        var_match = re.search(r"name '(\w+)' is not defined", error.error_message)
        if var_match:
            var_name = var_match.group(1)
            
            # Try to find where it should be defined (look for similar names)
            for i, line in enumerate(lines):
                # Check if variable is used but not defined
                if var_name in line and '=' not in line[:line.find(var_name)]:
                    # Look for similar variable names that might be typos
                    similar_vars = [v for v in re.findall(r'\b\w+\b', code) 
                                   if v != var_name and self._similarity(v, var_name) > 0.7]
                    
                    if similar_vars:
                        # Suggest fixing typo
                        most_similar = max(similar_vars, key=lambda x: self._similarity(x, var_name))
                        new_line = line.replace(var_name, most_similar)
                        patches.append(Patch(
                            line_number=i,
                            old_code=line,
                            new_code=new_line,
                            description=f"Fix typo: {var_name} -> {most_similar}",
                            patch_type='replace'
                        ))
                        break
        
        return patches
    
    def _fix_recursion_error(
        self,
        code: str,
        lines: List[str],
        target_line: Optional[int],
        error: ErrorAnalysis
    ) -> List[Patch]:
        """Fix RecursionError by adding/fixing base case."""
        patches = []
        
        try:
            tree = ast.parse(code)
            
            # Find recursive functions
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    # Check if function calls itself
                    has_recursion = False
                    for child in ast.walk(node):
                        if isinstance(child, ast.Call) and isinstance(child.func, ast.Name):
                            if child.func.id == node.name:
                                has_recursion = True
                                break
                    
                    if has_recursion:
                        # Check for base case - look for if statements with returns
                        has_base_case = False
                        for stmt in node.body:
                            if isinstance(stmt, ast.If):
                                # Check if it's a return statement (base case)
                                if any(isinstance(s, ast.Return) for s in ast.walk(stmt)):
                                    has_base_case = True
                                    break
                        
                        if not has_base_case:
                            # Add base case at the beginning
                            func_line = node.lineno - 1  # Convert to 0-indexed
                            
                            # Try to infer base case from function parameters
                            if node.args.args:
                                param = node.args.args[0].arg
                                
                                # Determine appropriate base case based on function name/context
                                func_name_lower = node.name.lower()
                                
                                if 'factorial' in func_name_lower or 'fact' in func_name_lower:
                                    base_case_code = f"    if {param} <= 1:\n        return 1"
                                elif 'fib' in func_name_lower:
                                    base_case_code = f"    if {param} <= 1:\n        return {param}"
                                elif 'sum' in func_name_lower or 'total' in func_name_lower:
                                    base_case_code = f"    if not {param} or len({param}) == 0:\n        return 0"
                                else:
                                    # Generic base case - try common patterns
                                    base_case_code = f"    if {param} <= 0:\n        return 0"
                                
                                # Find indentation level
                                if func_line + 1 < len(lines):
                                    first_body_line = lines[func_line + 1]
                                    if first_body_line.strip():  # Only if line is not empty
                                        indent = len(first_body_line) - len(first_body_line.lstrip())
                                        indent_str = ' ' * indent
                                        # Replace the default 4-space indent with actual indent
                                        # Preserve relative indentation for nested statements
                                        base_case_lines = base_case_code.split('\n')
                                        indented_lines = []
                                        for bline in base_case_lines:
                                            if bline.strip():
                                                # Count leading spaces in original
                                                original_indent = len(bline) - len(bline.lstrip())
                                                # Calculate relative indent (how many levels in)
                                                relative_indent = original_indent - 4  # Subtract base 4-space indent
                                                # Apply base indent + relative indent
                                                new_indent = indent + max(0, relative_indent)
                                                indented_lines.append(' ' * new_indent + bline.lstrip())
                                            else:
                                                indented_lines.append('')
                                        base_case_code = '\n'.join(indented_lines)
                                
                                patches.append(Patch(
                                    line_number=func_line + 1,
                                    old_code=lines[func_line + 1] if func_line + 1 < len(lines) else "",
                                    new_code=base_case_code,
                                    description=f"Add base case for recursive function {node.name}",
                                    patch_type='insert'
                                ))
                                break  # Only fix the first recursive function found
        except Exception as e:
            # If AST parsing fails, try simple pattern matching
            # Look for function definitions and add simple base case
            for i, line in enumerate(lines):
                if line.strip().startswith('def ') and '(' in line:
                    # Extract function name and first parameter
                    match = re.search(r'def\s+(\w+)\s*\([^)]*(\w+)', line)
                    if match:
                        func_name = match.group(1)
                        param = match.group(2)
                        
                        # Check if next lines contain recursive call
                        next_lines = '\n'.join(lines[i+1:min(i+10, len(lines))])
                        if func_name in next_lines:
                            # Determine base case based on function name
                            func_name_lower = func_name.lower()
                            indent = len(line) - len(line.lstrip())
                            indent_str = ' ' * (indent + 4)
                            
                            if 'factorial' in func_name_lower or 'fact' in func_name_lower:
                                base_case_code = f"{indent_str}if {param} <= 1:\n{indent_str}    return 1"
                            elif 'fib' in func_name_lower:
                                base_case_code = f"{indent_str}if {param} <= 1:\n{indent_str}    return {param}"
                            else:
                                base_case_code = f"{indent_str}if {param} <= 0:\n{indent_str}    return 0"
                            
                            patches.append(Patch(
                                line_number=i + 1,
                                old_code=lines[i + 1] if i + 1 < len(lines) else "",
                                new_code=base_case_code,
                                description=f"Add base case for recursive function {func_name}",
                                patch_type='insert'
                            ))
                            break
        
        return patches
    
    def _fix_zero_division(
        self,
        code: str,
        lines: List[str],
        target_line: Optional[int],
        error: ErrorAnalysis
    ) -> List[Patch]:
        """Fix ZeroDivisionError by adding zero check."""
        patches = []
        
        if target_line is not None and target_line < len(lines):
            line = lines[target_line]
            
            # Look for division operations
            div_pattern = r'(\w+)\s*/\s*(\w+)'
            match = re.search(div_pattern, line)
            
            if match:
                denominator = match.group(2)
                
                # Add check before division
                check_code = f"if {denominator} == 0:\n    raise ValueError('Division by zero')"
                
                patches.append(Patch(
                    line_number=target_line,
                    old_code=line,
                    new_code=f"{check_code}\n{line}",
                    description=f"Add zero check for division",
                    patch_type='insert'
                ))
        
        return patches
    
    def _fix_type_error(
        self,
        code: str,
        lines: List[str],
        target_line: Optional[int],
        error: ErrorAnalysis
    ) -> List[Patch]:
        """Fix TypeError by adding type conversions."""
        patches = []
        
        if target_line is not None and target_line < len(lines):
            line = lines[target_line]
            
            # Look for common type error patterns
            # Try to add int() or str() conversions
            if 'int' in error.error_message.lower():
                # Try to find where int conversion is needed
                num_pattern = r'(\w+)\s*[+\-*/]\s*(\w+)'
                match = re.search(num_pattern, line)
                if match:
                    var1, var2 = match.group(1), match.group(2)
                    new_line = line.replace(var1, f"int({var1})").replace(var2, f"int({var2})")
                    patches.append(Patch(
                        line_number=target_line,
                        old_code=line,
                        new_code=new_line,
                        description="Add type conversion",
                        patch_type='replace'
                    ))
        
        return patches
    
    def _generic_fix(
        self,
        code: str,
        lines: List[str],
        target_line: Optional[int],
        error: ErrorAnalysis
    ) -> List[Patch]:
        """Generic fix attempt when specific fixer not available."""
        patches = []
        
        # Try to use suggested fixes from error analysis
        if error.suggested_fixes:
            # This is a placeholder - in a real system, you'd use LLM or more sophisticated logic
            pass
        
        return patches
    
    def _similarity(self, s1: str, s2: str) -> float:
        """Calculate similarity between two strings."""
        return difflib.SequenceMatcher(None, s1, s2).ratio()
    
    def generate_unified_diff(self, original_code: str, patched_code: str) -> str:
        """Generate unified diff format."""
        original_lines = original_code.splitlines(keepends=True)
        patched_lines = patched_code.splitlines(keepends=True)
        
        diff = difflib.unified_diff(
            original_lines,
            patched_lines,
            fromfile='original',
            tofile='patched',
            lineterm=''
        )
        
        return '\n'.join(diff)

