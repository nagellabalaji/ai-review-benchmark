from fastapi import APIRouter, HTTPException
from typing import List
from app.core.database import store
from app.models.schemas import (
    BenchmarkRun,
    RunBenchmarkRequest,
    VerificationUpdateRequest,
    Finding,
)
from app.services.benchmark_service import BenchmarkService

router = APIRouter(prefix="/benchmarks", tags=["Benchmarks"])


@router.post("/run", response_model=BenchmarkRun)
async def run_benchmark(req: RunBenchmarkRequest):
    try:
        run = await BenchmarkService.run_benchmark(req)
        return run
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Benchmark execution failed: {e}")


@router.get("", response_model=List[BenchmarkRun])
def list_benchmark_runs():
    return store.get_all_benchmark_runs()


@router.get("/{run_id}", response_model=BenchmarkRun)
def get_benchmark_run(run_id: str):
    run = store.get_benchmark_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail=f"Benchmark run '{run_id}' not found")
    return run


@router.patch("/{run_id}/findings/{finding_id}/verify", response_model=Finding)
def update_finding_verification(
    run_id: str,
    finding_id: str,
    req: VerificationUpdateRequest,
):
    updates = {
        "verification_status": req.verification_status,
        "manual_notes": req.manual_notes,
    }
    if req.verification_evidence:
        updates["verification_evidence"] = req.verification_evidence

    updated_finding = store.update_finding(run_id, finding_id, updates)
    if not updated_finding:
        raise HTTPException(
            status_code=404,
            detail=f"Finding '{finding_id}' in run '{run_id}' not found",
        )
    return updated_finding
