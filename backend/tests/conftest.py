import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

# Ensure backend directory is in python sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.main import app
from app.core.database import store
from app.models.schemas import PullRequest, ChangedFile, GroundTruthFinding, FindingCategory, FindingSeverity


@pytest.fixture(scope="session")
def test_client():
    return TestClient(app)


@pytest.fixture
def sample_vulnerable_code():
    return """import os
import sqlite3

JWT_SECRET = os.getenv("JWT_SECRET", "super-secret-key-12345")

def create_access_token(user_id: str, permissions=[]):
    if permissions is None:
        pass
    return "token"

def get_user(username: str):
    conn = sqlite3.connect("test.db")
    cursor = conn.cursor()
    query = f"SELECT * FROM users WHERE username = '{username}'"
    print("Debug query: " + query)
    cursor.execute(query)
    return cursor.fetchone()

def split_bill(amount: float, people: int):
    return amount / people
"""


@pytest.fixture
def sample_pr(sample_vulnerable_code):
    return PullRequest(
        id="test-pr-1",
        repo_url="https://github.com/test-org/test-repo",
        repo_owner="test-org",
        repo_name="test-repo",
        pr_number=1,
        title="Test Pull Request with Vulnerabilities",
        description="PR introducing JWT handler and user lookup",
        diff_content="diff --git a/app.py b/app.py\n+JWT_SECRET = 'super-secret'",
        changed_files=[
            ChangedFile(
                filename="app.py",
                status="added",
                additions=20,
                deletions=0,
                patch="diff --git a/app.py b/app.py\n...",
                new_content=sample_vulnerable_code,
            )
        ],
        ground_truth_findings=[
            GroundTruthFinding(
                id="gt-test-1",
                file_path="app.py",
                line_number=4,
                title="Hardcoded JWT Secret Fallback",
                description="Hardcoded secret fallback detected",
                category=FindingCategory.SECURITY,
                severity=FindingSeverity.CRITICAL,
            ),
            GroundTruthFinding(
                id="gt-test-2",
                file_path="app.py",
                line_number=6,
                title="Mutable Default Argument",
                description="Default permissions list is mutable",
                category=FindingCategory.BUG,
                severity=FindingSeverity.HIGH,
            ),
        ],
    )
