def test_health_check(test_client):
    response = test_client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "service" in data


def test_list_pull_requests(test_client):
    response = test_client.get("/api/prs")
    assert response.status_code == 200
    prs = response.json()
    assert isinstance(prs, list)
    assert len(prs) >= 3  # Curated PRs populated


def test_get_specific_pull_request(test_client):
    prs_resp = test_client.get("/api/prs")
    first_pr = prs_resp.json()[0]
    pr_id = first_pr["id"]

    resp = test_client.get(f"/api/prs/{pr_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == pr_id
    assert len(data["changed_files"]) > 0


def test_list_reviewers(test_client):
    response = test_client.get("/api/reviewers")
    assert response.status_code == 200
    reviewers = response.json()
    assert len(reviewers) >= 3
    ids = [r["id"] for r in reviewers]
    assert "security" in ids
    assert "bug-detection" in ids
    assert "code-quality" in ids


def test_run_benchmark_and_verify_override(test_client):
    # 1. Run benchmark
    payload = {
        "pr_id": "curated-pr-101",
        "reviewer_ids": ["security", "bug-detection", "code-quality"],
        "force_simulation": True,
    }
    run_resp = test_client.post("/api/benchmarks/run", json=payload)
    assert run_resp.status_code == 200
    run_data = run_resp.json()
    run_id = run_data["id"]
    assert len(run_data["findings"]) > 0
    assert "security" in run_data["reviewer_metrics"]

    # 2. Get benchmark by id
    get_resp = test_client.get(f"/api/benchmarks/{run_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == run_id

    # 3. Test manual verification override
    first_finding = run_data["findings"][0]
    finding_id = first_finding["id"]
    update_payload = {
        "verification_status": "confirmed",
        "manual_notes": "Audited manually by QA team: Confirmed genuine risk.",
        "verification_evidence": "Manual exploit trace reproduction.",
    }
    patch_resp = test_client.patch(
        f"/api/benchmarks/{run_id}/findings/{finding_id}/verify",
        json=update_payload,
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.json()
    assert updated["verification_status"] == "confirmed"
    assert "Audited manually" in updated["manual_notes"]


def test_proofline_feedback_endpoints(test_client):
    resp = test_client.get("/api/proofline/feedback")
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) >= 5
    first_item = items[0]
    assert first_item["decision"] in ["accepted", "rejected"]


def test_reports_markdown_generation(test_client):
    resp = test_client.get("/api/reports/latest")
    assert resp.status_code == 200
    data = resp.json()
    assert "markdown" in data
    assert "# AI Review Benchmark" in data["markdown"]
