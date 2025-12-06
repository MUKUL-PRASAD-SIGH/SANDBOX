"""
Main API and CLI Interface
Provides REST API endpoints and command-line interface for the debugging sandbox.
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
import uvicorn
import sys
import argparse
from repair_controller import RepairController, RepairResult, RepairStatus


app = FastAPI(title="Local AI-Supervised Autonomous Debugging Sandbox")


class RepairRequest(BaseModel):
    code: str
    input_data: Optional[str] = None
    max_iterations: Optional[int] = 5
    timeout: Optional[int] = 5
    memory_limit_mb: Optional[int] = 256
    language: Optional[str] = "python"


class RepairResponse(BaseModel):
    status: str
    success: bool
    message: str
    total_iterations: int
    original_code: str
    final_code: str
    iterations: List[Dict]
    repair_log: str


@app.post("/repair", response_model=RepairResponse)
async def repair_endpoint(request: RepairRequest):
    """
    Main repair endpoint - accepts code and returns repaired version.
    """
    try:
        controller = RepairController(
            max_iterations=request.max_iterations or 5,
            timeout=request.timeout or 5,
            memory_limit_mb=request.memory_limit_mb or 256,
            language=request.language or "python"
        )
        
        result = controller.repair(request.code, request.input_data)
        
        # Convert iterations to dict for JSON serialization
        iterations_dict = []
        for iter_result in result.iterations:
            iterations_dict.append({
                "iteration": iter_result.iteration,
                "code": iter_result.code,
                "execution_status": iter_result.execution_result.status.value,
                "stdout": iter_result.execution_result.stdout,
                "stderr": iter_result.execution_result.stderr,
                "error_type": iter_result.error_analysis.error_type if iter_result.error_analysis else None,
                "error_message": iter_result.error_analysis.error_message if iter_result.error_analysis else None,
                "patches_count": len(iter_result.patches),
                "patches": [
                    {
                        "line_number": p.line_number + 1,  # Convert to 1-indexed
                        "description": p.description,
                        "patch_type": p.patch_type,
                        "old_code": p.old_code,
                        "new_code": p.new_code
                    }
                    for p in iter_result.patches
                ],
                "patched_code": iter_result.patched_code,
                "reasoning": iter_result.reasoning
            })
        
        repair_log = controller.get_repair_log(result)
        
        return RepairResponse(
            status=result.status.value,
            success=result.success,
            message=result.message,
            total_iterations=result.total_iterations,
            original_code=result.original_code,
            final_code=result.final_code,
            iterations=iterations_dict,
            repair_log=repair_log
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Local AI-Supervised Autonomous Debugging Sandbox",
        "version": "1.0.0",
        "endpoints": {
            "POST /repair": "Repair code automatically",
            "GET /": "API information"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


def run_cli():
    """Command-line interface."""
    parser = argparse.ArgumentParser(
        description="Local AI-Supervised Autonomous Debugging Sandbox"
    )
    parser.add_argument(
        "code_file",
        help="Path to file containing code to repair"
    )
    parser.add_argument(
        "--input",
        help="Path to input file (optional)"
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=5,
        help="Maximum repair iterations (default: 5)"
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=5,
        help="Execution timeout in seconds (default: 5)"
    )
    parser.add_argument(
        "--memory-limit",
        type=int,
        default=256,
        help="Memory limit in MB (default: 256)"
    )
    parser.add_argument(
        "--output",
        help="Path to save repaired code (optional)"
    )
    parser.add_argument(
        "--log",
        help="Path to save repair log (optional)"
    )
    
    args = parser.parse_args()
    
    # Read code file
    try:
        with open(args.code_file, 'r') as f:
            code = f.read()
    except Exception as e:
        print(f"Error reading code file: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Read input file if provided
    input_data = None
    if args.input:
        try:
            with open(args.input, 'r') as f:
                input_data = f.read()
        except Exception as e:
            print(f"Warning: Could not read input file: {e}", file=sys.stderr)
    
    # Create controller and repair
    controller = RepairController(
        max_iterations=args.max_iterations,
        timeout=args.timeout,
        memory_limit_mb=args.memory_limit
    )
    
    print("Starting repair process...", file=sys.stderr)
    result = controller.repair(code, input_data)
    
    # Print results
    print("\n" + "=" * 80)
    print("REPAIR RESULT")
    print("=" * 80)
    print(f"Status: {result.status.value}")
    print(f"Success: {result.success}")
    print(f"Total Iterations: {result.total_iterations}")
    print(f"Message: {result.message}")
    
    # Print repair log
    repair_log = controller.get_repair_log(result)
    print("\n" + repair_log)
    
    # Save repaired code if requested
    if args.output:
        try:
            with open(args.output, 'w') as f:
                f.write(result.final_code)
            print(f"\nRepaired code saved to: {args.output}", file=sys.stderr)
        except Exception as e:
            print(f"Error saving repaired code: {e}", file=sys.stderr)
    
    # Save log if requested
    if args.log:
        try:
            with open(args.log, 'w') as f:
                f.write(repair_log)
            print(f"Repair log saved to: {args.log}", file=sys.stderr)
        except Exception as e:
            print(f"Error saving log: {e}", file=sys.stderr)
    
    # Exit with appropriate code
    sys.exit(0 if result.success else 1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "server":
        # Run as API server
        uvicorn.run(app, host="0.0.0.0", port=8000)
    elif len(sys.argv) > 1:
        # Run as CLI
        run_cli()
    else:
        print("Usage:")
        print("  python main.py <code_file> [options]  - Run CLI")
        print("  python main.py server                  - Start API server")
        sys.exit(1)

