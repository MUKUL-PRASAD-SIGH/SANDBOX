"""
Repair Controller Module
Orchestrates the autonomous debugging loop: Run → Observe → Patch → Apply → Run
"""
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum
from sandbox_executor import SandboxExecutor, ExecutionResult, ExecutionStatus
from error_analyzer import ErrorAnalyzer, ErrorAnalysis
from patch_generator import PatchGenerator, Patch
from patch_applier import PatchApplier
import json


class RepairStatus(Enum):
    SUCCESS = "success"
    FAILED = "failed"
    MAX_ITERATIONS = "max_iterations"
    NO_PATCHES = "no_patches"


@dataclass
class IterationResult:
    """Result of a single repair iteration."""
    iteration: int
    code: str
    execution_result: ExecutionResult
    error_analysis: Optional[ErrorAnalysis]
    patches: List[Patch]
    patched_code: Optional[str] = None
    reasoning: str = ""


@dataclass
class RepairResult:
    """Final result of repair process."""
    status: RepairStatus
    original_code: str
    final_code: str
    iterations: List[IterationResult]
    total_iterations: int
    success: bool
    message: str = ""


class RepairController:
    """Controls the autonomous repair loop."""
    
    def __init__(
        self,
        max_iterations: int = 5,
        timeout: int = 5,
        memory_limit_mb: int = 256,
        language: str = "python"
    ):
        self.max_iterations = max_iterations
        self.executor = SandboxExecutor(timeout=timeout, memory_limit_mb=memory_limit_mb, language=language)
        self.error_analyzer = ErrorAnalyzer()
        self.patch_generator = PatchGenerator()
        self.patch_applier = PatchApplier()
    
    def repair(self, code: str, input_data: Optional[str] = None) -> RepairResult:
        """
        Main repair loop: Run → Observe → Patch → Apply → Run
        
        Args:
            code: Source code to repair
            input_data: Optional input for execution
            
        Returns:
            RepairResult with final status and all iterations
        """
        iterations = []
        current_code = code
        
        for iteration in range(1, self.max_iterations + 1):
            # Step 1: Run
            execution_result = self.executor.execute(current_code, input_data)
            
            # Step 2: Observe
            error_analysis = None
            if execution_result.status != ExecutionStatus.SUCCESS:
                error_analysis = self.error_analyzer.analyze(execution_result)
            
            # Step 3: Check if we're done
            if execution_result.status == ExecutionStatus.SUCCESS:
                # Success! No more repairs needed
                iteration_result = IterationResult(
                    iteration=iteration,
                    code=current_code,
                    execution_result=execution_result,
                    error_analysis=None,
                    patches=[],
                    reasoning="Execution successful - no repairs needed"
                )
                iterations.append(iteration_result)
                
                return RepairResult(
                    status=RepairStatus.SUCCESS,
                    original_code=code,
                    final_code=current_code,
                    iterations=iterations,
                    total_iterations=iteration,
                    success=True,
                    message=f"Repair successful after {iteration} iteration(s)"
                )
            
            # Step 4: Generate patches
            if not error_analysis:
                # Can't analyze error, stop
                iteration_result = IterationResult(
                    iteration=iteration,
                    code=current_code,
                    execution_result=execution_result,
                    error_analysis=None,
                    patches=[],
                    reasoning="Could not analyze error"
                )
                iterations.append(iteration_result)
                
                return RepairResult(
                    status=RepairStatus.NO_PATCHES,
                    original_code=code,
                    final_code=current_code,
                    iterations=iterations,
                    total_iterations=iteration,
                    success=False,
                    message="Could not analyze error to generate patches"
                )
            
            patches = self.patch_generator.generate_patch(current_code, error_analysis)
            
            if not patches:
                # No patches generated, stop
                iteration_result = IterationResult(
                    iteration=iteration,
                    code=current_code,
                    execution_result=execution_result,
                    error_analysis=error_analysis,
                    patches=[],
                    reasoning="No patches could be generated for this error"
                )
                iterations.append(iteration_result)
                
                return RepairResult(
                    status=RepairStatus.NO_PATCHES,
                    original_code=code,
                    final_code=current_code,
                    iterations=iterations,
                    total_iterations=iteration,
                    success=False,
                    message="No patches could be generated"
                )
            
            # Step 5: Apply patches
            patched_code = self.patch_applier.apply_patches(current_code, patches)
            
            # Generate reasoning
            reasoning = self._generate_reasoning(error_analysis, patches, execution_result)
            
            iteration_result = IterationResult(
                iteration=iteration,
                code=current_code,
                execution_result=execution_result,
                error_analysis=error_analysis,
                patches=patches,
                patched_code=patched_code,
                reasoning=reasoning
            )
            iterations.append(iteration_result)
            
            # Update code for next iteration
            current_code = patched_code
        
        # Max iterations reached
        return RepairResult(
            status=RepairStatus.MAX_ITERATIONS,
            original_code=code,
            final_code=current_code,
            iterations=iterations,
            total_iterations=self.max_iterations,
            success=False,
            message=f"Reached maximum iterations ({self.max_iterations}) without success"
        )
    
    def _generate_reasoning(
        self,
        error_analysis: ErrorAnalysis,
        patches: List[Patch],
        execution_result: ExecutionResult
    ) -> str:
        """Generate human-readable reasoning for the repair attempt."""
        reasoning_parts = []
        
        reasoning_parts.append(f"Error: {error_analysis.error_type}")
        if error_analysis.error_message:
            reasoning_parts.append(f"Message: {error_analysis.error_message}")
        if error_analysis.likely_cause:
            reasoning_parts.append(f"Likely cause: {error_analysis.likely_cause}")
        
        reasoning_parts.append(f"\nGenerated {len(patches)} patch(es):")
        for i, patch in enumerate(patches, 1):
            reasoning_parts.append(f"  {i}. {patch.description}")
            reasoning_parts.append(f"     Line {patch.line_number + 1}: {patch.patch_type}")
        
        return "\n".join(reasoning_parts)
    
    def get_repair_log(self, result: RepairResult) -> str:
        """Generate a detailed repair log."""
        log_lines = []
        log_lines.append("=" * 80)
        log_lines.append("AUTONOMOUS DEBUGGING REPAIR LOG")
        log_lines.append("=" * 80)
        log_lines.append(f"\nStatus: {result.status.value}")
        log_lines.append(f"Success: {result.success}")
        log_lines.append(f"Total Iterations: {result.total_iterations}")
        log_lines.append(f"Message: {result.message}")
        
        log_lines.append("\n" + "=" * 80)
        log_lines.append("ORIGINAL CODE")
        log_lines.append("=" * 80)
        log_lines.append(result.original_code)
        
        for iteration in result.iterations:
            log_lines.append("\n" + "-" * 80)
            log_lines.append(f"ITERATION {iteration.iteration}")
            log_lines.append("-" * 80)
            
            log_lines.append(f"\nCode:")
            log_lines.append(iteration.code)
            
            log_lines.append(f"\nExecution Status: {iteration.execution_result.status.value}")
            if iteration.execution_result.stdout:
                log_lines.append(f"\nStdout:")
                log_lines.append(iteration.execution_result.stdout)
            if iteration.execution_result.stderr:
                log_lines.append(f"\nStderr:")
                log_lines.append(iteration.execution_result.stderr)
            
            if iteration.error_analysis:
                log_lines.append(f"\nError Analysis:")
                log_lines.append(f"  Type: {iteration.error_analysis.error_type}")
                log_lines.append(f"  Message: {iteration.error_analysis.error_message}")
                if iteration.error_analysis.likely_cause:
                    log_lines.append(f"  Likely Cause: {iteration.error_analysis.likely_cause}")
            
            if iteration.patches:
                log_lines.append(f"\nPatches Applied ({len(iteration.patches)}):")
                for patch in iteration.patches:
                    log_lines.append(f"  - {patch.description}")
                    log_lines.append(f"    Line {patch.line_number + 1}: {patch.patch_type}")
                    log_lines.append(f"    Old: {patch.old_code[:60]}...")
                    log_lines.append(f"    New: {patch.new_code[:60]}...")
            
            if iteration.patched_code:
                log_lines.append(f"\nPatched Code:")
                log_lines.append(iteration.patched_code)
            
            log_lines.append(f"\nReasoning:")
            log_lines.append(iteration.reasoning)
        
        log_lines.append("\n" + "=" * 80)
        log_lines.append("FINAL CODE")
        log_lines.append("=" * 80)
        log_lines.append(result.final_code)
        log_lines.append("\n" + "=" * 80)
        
        return "\n".join(log_lines)

