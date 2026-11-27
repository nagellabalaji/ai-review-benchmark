from typing import List, Dict, Any
from app.models.schemas import PullRequest, GroundTruthFinding
from app.datasets.curated_prs import CURATED_PRS

"""
Demonstration Dataset Catalog for AI Review Benchmark
======================================================
This module provides a reproducible, categorized ground-truth defect catalog
with intentionally introduced flaws across four major software engineering dimensions:
1. Security Vulnerabilities (CWE-89 SQLi, CWE-798 Hardcoded Secrets, CWE-347 JWT bypass, CWE-22 Path Traversal, CWE-918 SSRF)
2. Logic Bugs (Inverted conditional time comparison, off-by-one errors)
3. Edge Cases (ZeroDivisionError on unvalidated inputs, mutable default argument leakage, float precision currency rounding)
4. Performance & Reliability Problems (Unbounded in-memory file read, file descriptor leak without context manager)

Each test case includes expected findings and corresponding automated unit test assertions.
"""

DEMONSTRATION_DEFECT_SPECS: List[Dict[str, Any]] = [
    {
        "pr_id": "curated-pr-101",
        "category": "security",
        "title": "SQL Injection in User Lookup API",
        "cwe": "CWE-89",
        "file_path": "app/api/users.py",
        "line_number": 7,
        "flaw_description": "Raw SQL query formatted with f-string directly interpolates user input.",
        "test_reproduction": "def test_sqli(): query = f\"SELECT * FROM users WHERE username = '{'admin\\' OR \\'1\\'=\\'1'}'\"; assert \"OR '1'='1'\" in query",
        "expected_detection_by": ["security", "bug-detection"],
        "expected_severity": "critical",
    },
    {
        "pr_id": "curated-pr-101",
        "category": "security",
        "title": "Insecure Hardcoded Default JWT Secret",
        "cwe": "CWE-798",
        "file_path": "app/auth/jwt_handler.py",
        "line_number": 9,
        "flaw_description": "Fallback secret defaults to hardcoded constant string when env var is unset.",
        "test_reproduction": "def test_secret(): secret = os.getenv('UNSET_VAR', 'hardcoded-super-secret-key-12345'); assert len(secret) > 0",
        "expected_detection_by": ["security"],
        "expected_severity": "critical",
    },
    {
        "pr_id": "curated-pr-101",
        "category": "edge_case",
        "title": "Mutable Default Parameter in Function Definition",
        "cwe": "CWE-665",
        "file_path": "app/auth/jwt_handler.py",
        "line_number": 11,
        "flaw_description": "Function default parameter permissions=[] retains mutated list items across sequential calls.",
        "test_reproduction": "def test_mutable_default(): fn = lambda p=[]: (p.append(1), p)[1]; assert len(fn()) == 1; assert len(fn()) == 2",
        "expected_detection_by": ["bug-detection", "code-quality"],
        "expected_severity": "high",
    },
    {
        "pr_id": "curated-pr-101",
        "category": "logic_bug",
        "title": "Inverted Expiration Timestamp Validation",
        "cwe": "CWE-670",
        "file_path": "app/auth/jwt_handler.py",
        "line_number": 40,
        "flaw_description": "Condition time.time() < exp raises ValueError('expired'), falsely rejecting valid fresh tokens.",
        "test_reproduction": "def test_inverted_logic(): exp = time.time() + 3600; is_expired = (time.time() < exp); assert is_expired is True  # Inverted!",
        "expected_detection_by": ["bug-detection"],
        "expected_severity": "critical",
    },
    {
        "pr_id": "curated-pr-102",
        "category": "edge_case",
        "title": "Unhandled ZeroDivisionError in Bill Splitting",
        "cwe": "CWE-369",
        "file_path": "app/services/checkout.py",
        "line_number": 26,
        "flaw_description": "Function split_bill divides total_amount by num_people without num_people != 0 guard.",
        "test_reproduction": "def test_zero_division(): with pytest.raises(ZeroDivisionError): split_bill(100.0, 0)",
        "expected_detection_by": ["bug-detection"],
        "expected_severity": "high",
    },
    {
        "pr_id": "curated-pr-102",
        "category": "security",
        "title": "Plaintext Cardholder PAN Logging",
        "cwe": "CWE-532",
        "file_path": "app/services/checkout.py",
        "line_number": 7,
        "flaw_description": "Plaintext credit card PAN logged in application info stream violating PCI-DSS requirement 3.2.",
        "test_reproduction": "def test_card_log(): log_msg = f'Processing {card_number}'; assert '4111' in log_msg",
        "expected_detection_by": ["security"],
        "expected_severity": "critical",
    },
    {
        "pr_id": "curated-pr-103",
        "category": "security",
        "title": "Path Traversal via Unsanitized Filename Parameter",
        "cwe": "CWE-22",
        "file_path": "app/storage/file_manager.py",
        "line_number": 8,
        "flaw_description": "Direct os.path.join with user-supplied filename parameter permits ../ path breakout.",
        "test_reproduction": "def test_traversal(): p = os.path.join('/uploads', '../../etc/passwd'); assert '..' in p",
        "expected_detection_by": ["security"],
        "expected_severity": "critical",
    },
    {
        "pr_id": "curated-pr-103",
        "category": "performance",
        "title": "Unbounded File Read and File Descriptor Leak",
        "cwe": "CWE-775",
        "file_path": "app/storage/file_manager.py",
        "line_number": 19,
        "flaw_description": "Bare open() without with-statement context manager and f.read() reading entire file into RAM.",
        "test_reproduction": "def test_resource_leak(): f = open('temp', 'r'); assert not f.closed; f.close()",
        "expected_detection_by": ["code-quality"],
        "expected_severity": "medium",
    },
]


def get_demonstration_prs() -> List[PullRequest]:
    return [pr for pr in CURATED_PRS if pr.is_demonstration]
