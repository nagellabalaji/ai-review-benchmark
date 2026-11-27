from fastapi import APIRouter, HTTPException, Response
from app.core.database import store
from app.services.report_generator import ReportGenerator

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/{run_id}/markdown")
def get_benchmark_report_markdown(run_id: str, download: bool = False):
    run = store.get_benchmark_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail=f"Benchmark run '{run_id}' not found")

    pr = store.get_pr(run.pr_id)
    proofline_items = store.get_proofline_feedback()

    md_content = ReportGenerator.generate_markdown_report(run, pr, proofline_items)

    # Save to disk as well
    ReportGenerator.save_report_to_file(md_content, f"benchmark_report_{run_id}.md")
    ReportGenerator.save_report_to_file(md_content, "benchmark_report.md")

    if download:
        return Response(
            content=md_content,
            media_type="text/markdown",
            headers={"Content-Disposition": f"attachment; filename=benchmark_report_{run_id}.md"},
        )
    return {"run_id": run_id, "markdown": md_content}


@router.get("/latest")
def get_latest_report():
    runs = store.get_all_benchmark_runs()
    if not runs:
        # Generate on first curated PR if no runs exist
        all_prs = store.get_all_prs()
        if not all_prs:
            raise HTTPException(status_code=404, detail="No benchmarks or pull requests found")
        return {"message": "No runs executed yet", "has_runs": False}

    latest_run = runs[0]
    pr = store.get_pr(latest_run.pr_id)
    proofline_items = store.get_proofline_feedback()
    md_content = ReportGenerator.generate_markdown_report(latest_run, pr, proofline_items)

    ReportGenerator.save_report_to_file(md_content, "benchmark_report.md")
    return {"run_id": latest_run.id, "markdown": md_content, "has_runs": True}
