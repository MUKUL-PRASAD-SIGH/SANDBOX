"""
Patch Applier Module
Applies patches to source code.
"""
from typing import List
from patch_generator import Patch


class PatchApplier:
    """Applies patches to source code."""
    
    def apply_patches(self, code: str, patches: List[Patch]) -> str:
        """
        Apply a list of patches to code.
        
        Args:
            code: Original source code
            patches: List of Patch objects to apply
            
        Returns:
            Patched code
        """
        lines = code.split('\n')
        
        # Sort patches by line number in reverse order to avoid index shifting
        sorted_patches = sorted(patches, key=lambda p: p.line_number, reverse=True)
        
        for patch in sorted_patches:
            line_num = patch.line_number
            
            if patch.patch_type == 'replace':
                if line_num < len(lines):
                    lines[line_num] = patch.new_code
                else:
                    # Append if line doesn't exist
                    lines.append(patch.new_code)
            
            elif patch.patch_type == 'insert':
                # Insert new code before the line
                new_lines = patch.new_code.split('\n')
                lines[line_num:line_num] = new_lines
            
            elif patch.patch_type == 'delete':
                if line_num < len(lines):
                    del lines[line_num]
        
        return '\n'.join(lines)
    
    def apply_unified_diff(self, code: str, diff: str) -> str:
        """
        Apply a unified diff to code.
        
        Args:
            code: Original source code
            diff: Unified diff string
            
        Returns:
            Patched code
        """
        lines = code.split('\n')
        diff_lines = diff.split('\n')
        
        # Parse unified diff
        i = 0
        while i < len(diff_lines):
            line = diff_lines[i]
            
            if line.startswith('@@'):
                # Parse hunk header: @@ -start,count +start,count @@
                match = __import__('re').search(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', line)
                if match:
                    old_start = int(match.group(1)) - 1  # Convert to 0-indexed
                    old_count = int(match.group(2)) if match.group(2) else 1
                    new_start = int(match.group(3)) - 1
                    
                    i += 1
                    hunk_lines = []
                    
                    # Collect hunk lines
                    while i < len(diff_lines) and not diff_lines[i].startswith('@@'):
                        hunk_lines.append(diff_lines[i])
                        i += 1
                    
                    # Apply hunk
                    new_lines = []
                    for hunk_line in hunk_lines:
                        if hunk_line.startswith('-'):
                            # Remove line
                            continue
                        elif hunk_line.startswith('+'):
                            # Add line
                            new_lines.append(hunk_line[1:])
                        elif hunk_line.startswith(' '):
                            # Keep line
                            new_lines.append(hunk_line[1:])
                    
                    # Replace lines in original code
                    if old_start < len(lines):
                        lines[old_start:old_start + old_count] = new_lines
                    else:
                        lines.extend(new_lines)
            else:
                i += 1
        
        return '\n'.join(lines)

