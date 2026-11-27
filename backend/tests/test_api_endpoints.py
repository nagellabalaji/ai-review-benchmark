from app.models.schemas import ReviewerConfig, ProoflineFeedbackItem, VerificationStatus


def test_endpoint_health(test_client):
    """GET /api/health"""
    response = test_client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "service" in data
    assert "version" in data


def test_endpoint_list_prs(test_client):
    """GET /api/prs"""
    response = test_client.get("/api/prs")
    assert response.status_code == 200
    prs = response.json()
    assert isinstance(prs, list)
    assert len(prs) >= 3


def test_endpoint_get_pr_by_id(test_client):
    """GET /api/prs/{pr_id} (both 200 and 404)"""
    prs_resp = test_client.get("/api/prs")
    first_pr = prs_resp.json()[0]
    pr_id = first_pr["id"]

    # 200
    resp = test_client.get(f"/api/prs/{pr_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == pr_id
    assert len(data["changed_files"]) > 0

    # 404
    resp_404 = test_client.get("/api/prs/non-existent-pr-999")
    assert resp_404.status_code == 404
    assert "not found" in resp_404.json()["detail"].lower()


def test_endpoint_post_prs_fetch_invalid(test_client):
    """POST /api/prs/fetch (validation error / bad input handling)"""
    resp = test_client.post("/api/prs/fetch", json={"repo_url": "invalid-url"})
    assert resp.status_code == 400
    assert "Could not parse" in resp.json()["detail"]


def test_endpoint_list_reviewers(test_client):
    """GET /api/reviewers"""
    response = test_client.get("/api/reviewers")
    assert response.status_code == 200
    reviewers = response.json()
    assert len(reviewers) >= 3
    ids = [r["id"] for r in reviewers]
    assert "security" in ids
    assert "bug-detection" in ids
    assert "code-quality" in ids


def test_endpoint_get_reviewer_by_id(test_client):
    """GET /api/reviewers/{reviewer_id} (both 200 and 404)"""
    # 200
    resp = test_client.get("/api/reviewers/security")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == "security"
    assert "OWASP" in str(data["focus_areas"])

    # 404
    resp_404 = test_client.get("/api/reviewers/non-existent-reviewer-xyz")
    assert resp_404.status_code == 404


def test_endpoint_post_reviewers(test_client):
    """POST /api/reviewers (create/update config)"""
    new_reviewer = {
        "id": "custom-arch-reviewer",
        "name": "Custom Architecture Reviewer",
        "role_description": "Reviews system architecture contracts",
        "focus_areas": ["System boundaries", "Dependency inversion"],
        "system_prompt": "You are a software architect.",
        "model_name": "gpt-4o",
        "temperature": 0.1,
        "enabled": True,
        "color": "#6366f1",
    }
    resp = test_client.post("/api/reviewers", json=new_reviewer)
    assert resp.status_code == 200
    saved = resp.json()
    assert saved["id"] == "custom-arch-reviewer"

    # Verify persisted
    get_resp = test_client.get("/api/reviewers/custom-arch-reviewer")
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Custom Architecture Reviewer"


def test_endpoint_run_benchmark(test_client):
    """POST /api/benchmarks/run"""
    payload = {
        "pr_id": "curated-pr-101",
        "reviewer_ids": ["security", "bug-detection", "code-quality"],
        "force_simulation": True,
    }
    run_resp = test_client.post("/api/benchmarks/run", json=payload)
    assert run_resp.status_code == 200
    run_data = run_resp.json()
    assert run_data["pr_id"] == "curated-pr-101"
    assert len(run_data["findings"]) > 0
    assert "security" in run_data["reviewer_metrics"]
    assert run_data["overall_metrics"]["total_findings"] > 0


def test_endpoint_list_benchmarks(test_client):
    """GET /api/benchmarks"""
    resp = test_client.get("/api/benchmarks")
    assert resp.status_code == 200
    runs = resp.json()
    assert isinstance(runs, list)
    assert len(runs) > 0


def test_endpoint_get_benchmark_by_id(test_client):
    """GET /api/benchmarks/{run_id} (both 200 and 404)"""
    runs = test_client.get("/api/benchmarks").json()
    run_id = runs[0]["id"]

    # 200
    resp = test_client.get(f"/api/benchmarks/{run_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == run_id

    # 404
    resp_404 = test_client.get("/api/benchmarks/non-existent-run-999")
    assert resp_404.status_code == 404


def test_endpoint_patch_finding_verification(test_client):
    """PATCH /api/benchmarks/{run_id}/findings/{finding_id}/verify (both 200 and 404)"""
    runs = test_client.get("/api/benchmarks").json()
    run = runs[0]
    run_id = run["id"]
    finding = run["findings"][0]
    finding_id = finding["id"]

    # 200
    update_payload = {
        "verification_status": "confirmed",
        "manual_notes": "Audited manually by QA team: Confirmed genuine risk.",
        "verification_evidence": "Dynamic test execution confirmed vulnerability.",
    }
    patch_resp = test_client.patch(
        f"/api/benchmarks/{run_id}/findings/{finding_id}/verify",
        json=update_payload,
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.json()
    assert updated["verification_status"] == "confirmed"
    assert "Audited manually" in updated["manual_notes"]

    # 404 for invalid finding id
    resp_404 = test_client.patch(
        f"/api/benchmarks/{run_id}/findings/invalid-finding-id/verify",
        json=update_payload,
    )
    assert resp_404.status_code == 404


def test_endpoint_get_proofline_feedback(test_client):
    """GET /api/proofline/feedback"""
    resp = test_client.get("/api/proofline/feedback")
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) >= 5
    assert any(item["decision"] == "accepted" for item in items)
    assert any(item["decision"] == "rejected" for item in items)


def test_endpoint_post_proofline_feedback(test_client):
    """POST /api/proofline/feedback"""
    new_item = {
        "id": "pf-test-new",
        "pr_or_commit": "PR #4: Security Enhancements",
        "file_path": "backend/app/verification/engine.py",
        "line_number": 50,
        "category": "Reliability",
        "severity": "Medium",
        "proofline_feedback": "Ensure dynamic tests time out if infinite recursion occurs.",
        "decision": "accepted",
        "reasoning": "Adding a timeout prevents deadlocks during dynamic test runs.",
        "code_changes_made": "Added timeout wrapper in test runner.",
        "validation_results": "Verified tests abort after 500ms.",
    }
    resp = test_client.post("/api/proofline/feedback", json=new_item)
    assert resp.status_code == 200
    assert resp.json()["id"] == "pf-test-new"


def test_endpoint_patch_proofline_feedback(test_client):
    """PATCH /api/proofline/feedback/{item_id} (both 200 and 404)"""
    # 200
    patch_resp = test_client.patch(
        "/api/proofline/feedback/pf-001",
        json={"reasoning": "Updated rationale following team engineering review."},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["reasoning"] == "Updated rationale following team engineering review."

    # 404
    resp_404 = test_client.patch(
        "/api/proofline/feedback/non-existent-pf-item",
        json={"reasoning": "test"},
    )
    assert resp_404.status_code == 404


def test_endpoint_get_report_markdown(test_client):
    """GET /api/reports/{run_id}/markdown (both json and download, and 404)"""
    runs = test_client.get("/api/benchmarks").json()
    run_id = runs[0]["id"]

    # JSON response
    resp = test_client.get(f"/api/reports/{run_id}/markdown")
    assert resp.status_code == 200
    data = resp.json()
    assert data["run_id"] == run_id
    assert "# AI Review Benchmark" in data["markdown"]

    # Download attachment response
    dl_resp = test_client.get(f"/api/reports/{run_id}/markdown?download=true")
    assert dl_resp.status_code == 200
    assert "attachment" in dl_resp.headers.get("Content-Disposition", "")
    assert dl_resp.text.startswith("# AI Review Benchmark")

    # 404
    resp_404 = test_client.get("/api/reports/non-existent-run-id/markdown")
    assert resp_404.status_code == 404


def test_endpoint_get_report_latest(test_client):
    """GET /api/reports/latest"""
    resp = test_client.get("/api/reports/latest")
    assert resp.status_code == 200
    data = resp.json()
    assert "markdown" in data
    assert data["has_runs"] is True
