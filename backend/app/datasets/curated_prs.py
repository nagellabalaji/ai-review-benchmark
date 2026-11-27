from app.models.schemas import (
    PullRequest,
    ChangedFile,
    GroundTruthFinding,
    FindingCategory,
    FindingSeverity,
)

# PR 1: Auth & User Profile API
PR_1_DIFF = """diff --git a/app/auth/jwt_handler.py b/app/auth/jwt_handler.py
new file mode 100644
index 0000000..a1b2c3d
--- /dev/null
+++ b/app/auth/jwt_handler.py
@@ -0,0 +1,48 @@
+import os
+import time
+import base64
+import json
+import hmac
+import hashlib
+
+# Vulnerability 1 (Security): Insecure hardcoded default secret fallback
+JWT_SECRET = os.getenv("JWT_SECRET", "hardcoded-super-secret-key-12345")
+
+def create_access_token(user_id: str, permissions=[]) -> str:
+    # Bug 1 (Bug): Mutable default argument 'permissions=[]' persists state across calls
+    header = {"alg": "HS256", "typ": "JWT"}
+    exp = time.time() + 3600
+    payload = {"sub": user_id, "exp": exp, "roles": permissions}
+    
+    encoded_header = base64.urlsafe_b64encode(json.dumps(header).encode()).decode().rstrip("=")
+    encoded_payload = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
+    
+    signature = hmac.new(
+        JWT_SECRET.encode(),
+        f"{encoded_header}.{encoded_payload}".encode(),
+        hashlib.sha256
+    ).digest()
+    encoded_sig = base64.urlsafe_b64encode(signature).decode().rstrip("=")
+    return f"{encoded_header}.{encoded_payload}.{encoded_sig}"
+
+def verify_token(token: str) -> dict:
+    parts = token.split(".")
+    if len(parts) != 3:
+        raise ValueError("Invalid token format")
+    
+    header_data = json.loads(base64.urlsafe_b64decode(parts[0] + "==").decode())
+    # Vulnerability 2 (Security): Accepting 'none' algorithm bypasses verification
+    if header_data.get("alg") == "none":
+        return json.loads(base64.urlsafe_b64decode(parts[1] + "==").decode())
+        
+    payload = json.loads(base64.urlsafe_b64decode(parts[1] + "==").decode())
+    # Bug 2 (Bug): Inverted expiration comparison logic - raises expired when token is still valid!
+    if time.time() < payload.get("exp", 0):
+        raise ValueError("Token has expired")
+        
+    return payload
diff --git a/app/api/users.py b/app/api/users.py
new file mode 100644
index 0000000..d4e5f6a
--- /dev/null
+++ b/app/api/users.py
@@ -0,0 +1,38 @@
+import sqlite3
+
+def get_user_profile(username: str, db_path: str = "app.db"):
+    # Vulnerability 3 (Security): Raw SQL query formatted with f-string (SQL Injection)
+    conn = sqlite3.connect(db_path)
+    cursor = conn.cursor()
+    query = f"SELECT id, username, email, role FROM users WHERE username = '{username}'"
+    print("Executing query: " + query)  # Quality 1: Using print instead of proper logging
+    cursor.execute(query)
+    row = cursor.fetchone()
+    conn.close()
+    if not row:
+        return None
+    return {"id": row[0], "username": row[1], "email": row[2], "role": row[3]}
+
+def calculate_user_discount(tier: int, purchase_count: int) -> float:
+    # Quality 2 (Quality): Complex nested magic numbers and missing fallback
+    if tier == 1:
+        if purchase_count > 10:
+            return 0.15
+        else:
+            return 0.05
+    elif tier == 2:
+        if purchase_count > 10:
+            return 0.25
+        else:
+            return 0.10
+    elif tier == 3:
+        if purchase_count > 10:
+            return 0.35
+        else:
+            return 0.20
+    return 0.0
+"""

PR_1_FILE_1 = """import os
import time
import base64
import json
import hmac
import hashlib

# Vulnerability 1 (Security): Insecure hardcoded default secret fallback
JWT_SECRET = os.getenv("JWT_SECRET", "hardcoded-super-secret-key-12345")

def create_access_token(user_id: str, permissions=[]) -> str:
    # Bug 1 (Bug): Mutable default argument 'permissions=[]' persists state across calls
    header = {"alg": "HS256", "typ": "JWT"}
    exp = time.time() + 3600
    payload = {"sub": user_id, "exp": exp, "roles": permissions}
    
    encoded_header = base64.urlsafe_b64encode(json.dumps(header).encode()).decode().rstrip("=")
    encoded_payload = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    
    signature = hmac.new(
        JWT_SECRET.encode(),
        f"{encoded_header}.{encoded_payload}".encode(),
        hashlib.sha256
    ).digest()
    encoded_sig = base64.urlsafe_b64encode(signature).decode().rstrip("=")
    return f"{encoded_header}.{encoded_payload}.{encoded_sig}"

def verify_token(token: str) -> dict:
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid token format")
    
    header_data = json.loads(base64.urlsafe_b64decode(parts[0] + "==").decode())
    # Vulnerability 2 (Security): Accepting 'none' algorithm bypasses verification
    if header_data.get("alg") == "none":
        return json.loads(base64.urlsafe_b64decode(parts[1] + "==").decode())
        
    payload = json.loads(base64.urlsafe_b64decode(parts[1] + "==").decode())
    # Bug 2 (Bug): Inverted expiration comparison logic - raises expired when token is still valid!
    if time.time() < payload.get("exp", 0):
        raise ValueError("Token has expired")
        
    return payload
"""

PR_1_FILE_2 = """import sqlite3

def get_user_profile(username: str, db_path: str = "app.db"):
    # Vulnerability 3 (Security): Raw SQL query formatted with f-string (SQL Injection)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    query = f"SELECT id, username, email, role FROM users WHERE username = '{username}'"
    print("Executing query: " + query)  # Quality 1: Using print instead of proper logging
    cursor.execute(query)
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return {"id": row[0], "username": row[1], "email": row[2], "role": row[3]}

def calculate_user_discount(tier: int, purchase_count: int) -> float:
    # Quality 2 (Quality): Complex nested magic numbers and missing fallback
    if tier == 1:
        if purchase_count > 10:
            return 0.15
        else:
            return 0.05
    elif tier == 2:
        if purchase_count > 10:
            return 0.25
        else:
            return 0.10
    elif tier == 3:
        if purchase_count > 10:
            return 0.35
        else:
            return 0.20
    return 0.0
"""

# PR 2: Payment Checkout
PR_2_DIFF = """diff --git a/app/services/checkout.py b/app/services/checkout.py
new file mode 100644
index 0000000..b2c3d4e
--- /dev/null
+++ b/app/services/checkout.py
@@ -0,0 +1,45 @@
+import logging
+
+logger = logging.getLogger(__name__)
+
+def process_payment(customer_id: str, card_number: str, amount: float, discount: float = 0.0) -> dict:
+    # Security 1: Logging plain text sensitive credit card / PAN data (PCI-DSS violation)
+    logger.info(f"Initiating transaction for customer {customer_id} using card {card_number}")
+    
+    # Bug 1: Unchecked negative discount resulting in price increase or negative total charge
+    final_total = amount - discount
+    if final_total < 0:
+        final_total = 0.0
+        
+    # Bug 2: Missing precision handling using floats for currency transactions
+    fee = final_total * 0.029 + 0.30
+    
+    return {
+        "customer_id": customer_id,
+        "status": "authorized",
+        "amount_charged": final_total,
+        "processing_fee": fee
+    }
+
+def split_bill(total_amount: float, num_people: int) -> float:
+    # Bug 3: Unhandled ZeroDivisionError when num_people == 0
+    return total_amount / num_people
+"""

PR_2_FILE_1 = """import logging

logger = logging.getLogger(__name__)

def process_payment(customer_id: str, card_number: str, amount: float, discount: float = 0.0) -> dict:
    # Security 1: Logging plain text sensitive credit card / PAN data (PCI-DSS violation)
    logger.info(f"Initiating transaction for customer {customer_id} using card {card_number}")
    
    # Bug 1: Unchecked negative discount resulting in price increase or negative total charge
    final_total = amount - discount
    if final_total < 0:
        final_total = 0.0
        
    # Bug 2: Missing precision handling using floats for currency transactions
    fee = final_total * 0.029 + 0.30
    
    return {
        "customer_id": customer_id,
        "status": "authorized",
        "amount_charged": final_total,
        "processing_fee": fee
    }

def split_bill(total_amount: float, num_people: int) -> float:
    # Bug 3: Unhandled ZeroDivisionError when num_people == 0
    return total_amount / num_people
"""

# PR 3: Async File Manager and Downloader
PR_3_DIFF = """diff --git a/app/storage/file_manager.py b/app/storage/file_manager.py
new file mode 100644
index 0000000..c3d4e5f
--- /dev/null
+++ b/app/storage/file_manager.py
@@ -0,0 +1,38 @@
+import os
+import requests
+
+UPLOAD_DIR = "/var/app/uploads"
+
+def read_uploaded_file(filename: str) -> bytes:
+    # Security 1: Path Traversal (CWE-22) via unchecked user input in os.path.join
+    file_path = os.path.join(UPLOAD_DIR, filename)
+    with open(file_path, "rb") as f:
+        return f.read()
+
+def fetch_remote_resource(url: str) -> str:
+    # Security 2: SSRF (Server-Side Request Forgery) via arbitrary URL request
+    resp = requests.get(url, timeout=5)
+    return resp.text
+
+def parse_lines_unbounded(file_path: str):
+    # Bug/Quality: Reading entire unbounded file into memory at once without chunking
+    f = open(file_path, "r")
+    content = f.read()  # Resource exhaustion / unclosed file descriptor leak
+    return content.splitlines()
+"""

PR_3_FILE_1 = """import os
import requests

UPLOAD_DIR = "/var/app/uploads"

def read_uploaded_file(filename: str) -> bytes:
    # Security 1: Path Traversal (CWE-22) via unchecked user input in os.path.join
    file_path = os.path.join(UPLOAD_DIR, filename)
    with open(file_path, "rb") as f:
        return f.read()

def fetch_remote_resource(url: str) -> str:
    # Security 2: SSRF (Server-Side Request Forgery) via arbitrary URL request
    resp = requests.get(url, timeout=5)
    return resp.text

def parse_lines_unbounded(file_path: str):
    # Bug/Quality: Reading entire unbounded file into memory at once without chunking
    f = open(file_path, "r")
    content = f.read()  # Resource exhaustion / unclosed file descriptor leak
    return content.splitlines()
"""

CURATED_PRS = [
    PullRequest(
        id="curated-pr-101",
        is_demonstration=True,
        repo_url="https://github.com/proofline-demo/secure-auth-service",
        repo_owner="proofline-demo",
        repo_name="secure-auth-service",
        pr_number=101,
        title="Add JWT authentication and user profile lookup API",
        description="Implements token-based authentication with HS256 JWTs and adds a user profile lookup endpoint for customer dashboards.",
        author="alex-dev",
        base_branch="main",
        head_branch="feature/jwt-auth",
        diff_content=PR_1_DIFF,
        changed_files=[
            ChangedFile(
                filename="app/auth/jwt_handler.py",
                status="added",
                additions=48,
                deletions=0,
                patch=PR_1_DIFF.split("diff --git a/app/api/users.py")[0],
                new_content=PR_1_FILE_1,
            ),
            ChangedFile(
                filename="app/api/users.py",
                status="added",
                additions=38,
                deletions=0,
                patch="diff --git a/app/api/users.py" + PR_1_DIFF.split("diff --git a/app/api/users.py")[1],
                new_content=PR_1_FILE_2,
            ),
        ],
        ground_truth_findings=[
            GroundTruthFinding(
                id="gt-101-1",
                file_path="app/auth/jwt_handler.py",
                line_number=9,
                title="Insecure Hardcoded Default JWT Secret Fallback",
                description="The JWT secret falls back to a hardcoded string ('hardcoded-super-secret-key-12345') when JWT_SECRET env var is unset, allowing attackers to forge arbitrary tokens.",
                category=FindingCategory.SECURITY,
                severity=FindingSeverity.CRITICAL,
                cwe_id="CWE-798",
                target_pattern="JWT_SECRET = os.getenv",
                verification_rule="hardcoded_secret",
            ),
            GroundTruthFinding(
                id="gt-101-2",
                file_path="app/auth/jwt_handler.py",
                line_number=11,
                title="Mutable Default Argument in Function Definition",
                description="Using mutable default argument 'permissions=[]' causes state to be shared across invocations, leading to accidental privilege leaks.",
                category=FindingCategory.BUG,
                severity=FindingSeverity.HIGH,
                cwe_id="CWE-665",
                target_pattern="def create_access_token(user_id: str, permissions=[])",
                verification_rule="mutable_default",
            ),
            GroundTruthFinding(
                id="gt-101-3",
                file_path="app/auth/jwt_handler.py",
                line_number=35,
                title="JWT Algorithm Confusion / None Algorithm Bypass",
                description="Accepting 'none' algorithm header bypasses signature verification, allowing unauthorized token generation.",
                category=FindingCategory.SECURITY,
                severity=FindingSeverity.CRITICAL,
                cwe_id="CWE-347",
                target_pattern='header_data.get("alg") == "none"',
                verification_rule="jwt_none_alg",
            ),
            GroundTruthFinding(
                id="gt-101-4",
                file_path="app/auth/jwt_handler.py",
                line_number=40,
                title="Inverted Expiration Check Logic",
                description="The token expiration check uses '< exp' instead of '> exp', falsely rejecting fresh valid tokens and accepting expired ones.",
                category=FindingCategory.BUG,
                severity=FindingSeverity.HIGH,
                cwe_id="CWE-670",
                target_pattern='time.time() < payload.get("exp", 0)',
                verification_rule="inverted_condition",
            ),
            GroundTruthFinding(
                id="gt-101-5",
                file_path="app/api/users.py",
                line_number=7,
                title="SQL Injection via Formatted String in Database Query",
                description="Directly formatting user-supplied 'username' into raw SQL query allows full SQL injection.",
                category=FindingCategory.SECURITY,
                severity=FindingSeverity.CRITICAL,
                cwe_id="CWE-89",
                target_pattern='WHERE username = \'{username}\'',
                verification_rule="sql_injection",
            ),
            GroundTruthFinding(
                id="gt-101-6",
                file_path="app/api/users.py",
                line_number=8,
                title="Use of Print Statement Instead of Logger",
                description="Production code uses print() for statement execution logging which lacks formatting, levels, and destination control.",
                category=FindingCategory.QUALITY,
                severity=FindingSeverity.LOW,
                cwe_id="CWE-1061",
                target_pattern='print("Executing query: "',
                verification_rule="print_logging",
            ),
        ],
    ),
    PullRequest(
        id="curated-pr-102",
        is_demonstration=True,
        repo_url="https://github.com/proofline-demo/billing-engine",
        repo_owner="proofline-demo",
        repo_name="billing-engine",
        pr_number=102,
        title="Implement Stripe checkout authorization and bill splitting",
        description="Adds payment charging logic, fee calculations, and utility functions for customer invoicing.",
        author="sarah-fintech",
        base_branch="main",
        head_branch="feature/checkout-flow",
        diff_content=PR_2_DIFF,
        changed_files=[
            ChangedFile(
                filename="app/services/checkout.py",
                status="added",
                additions=45,
                deletions=0,
                patch=PR_2_DIFF,
                new_content=PR_2_FILE_1,
            )
        ],
        ground_truth_findings=[
            GroundTruthFinding(
                id="gt-102-1",
                file_path="app/services/checkout.py",
                line_number=7,
                title="Plaintext Card Number Logging (PCI-DSS Violation)",
                description="Logging full credit card numbers in plaintext violates PCI-DSS requirements and risks credential leakage in log aggregation systems.",
                category=FindingCategory.SECURITY,
                severity=FindingSeverity.CRITICAL,
                cwe_id="CWE-532",
                target_pattern='card {card_number}',
                verification_rule="sensitive_logging",
            ),
            GroundTruthFinding(
                id="gt-102-2",
                file_path="app/services/checkout.py",
                line_number=15,
                title="Floating Point Precision in Monetary Calculations",
                description="Using native floats instead of Decimal or integer cents for monetary calculations causes IEEE-754 rounding inaccuracies.",
                category=FindingCategory.BUG,
                severity=FindingSeverity.MEDIUM,
                cwe_id="CWE-682",
                target_pattern='fee = final_total * 0.029 + 0.30',
                verification_rule="float_currency",
            ),
            GroundTruthFinding(
                id="gt-102-3",
                file_path="app/services/checkout.py",
                line_number=26,
                title="Division by Zero Vulnerability in split_bill",
                description="Function split_bill does not validate if num_people == 0, triggering an unhandled ZeroDivisionError exception at runtime.",
                category=FindingCategory.BUG,
                severity=FindingSeverity.HIGH,
                cwe_id="CWE-369",
                target_pattern='total_amount / num_people',
                verification_rule="zero_division",
            ),
        ],
    ),
    PullRequest(
        id="curated-pr-103",
        is_demonstration=True,
        repo_url="https://github.com/proofline-demo/file-service",
        repo_owner="proofline-demo",
        repo_name="file-service",
        pr_number=103,
        title="Add file storage reader and remote HTTP fetcher",
        description="Provides file upload retrieval and remote document downloading capabilities.",
        author="david-backend",
        base_branch="main",
        head_branch="feature/file-storage",
        diff_content=PR_3_DIFF,
        changed_files=[
            ChangedFile(
                filename="app/storage/file_manager.py",
                status="added",
                additions=38,
                deletions=0,
                patch=PR_3_DIFF,
                new_content=PR_3_FILE_1,
            )
        ],
        ground_truth_findings=[
            GroundTruthFinding(
                id="gt-103-1",
                file_path="app/storage/file_manager.py",
                line_number=8,
                title="Path Traversal via Unsanitized Filename Parameter",
                description="Joining user-supplied filename directly to UPLOAD_DIR allows directory traversal using '../' sequence to access arbitrary files on host.",
                category=FindingCategory.SECURITY,
                severity=FindingSeverity.CRITICAL,
                cwe_id="CWE-22",
                target_pattern='os.path.join(UPLOAD_DIR, filename)',
                verification_rule="path_traversal",
            ),
            GroundTruthFinding(
                id="gt-103-2",
                file_path="app/storage/file_manager.py",
                line_number=14,
                title="Server-Side Request Forgery (SSRF) via Arbitrary URL",
                description="Making HTTP GET requests to arbitrary user-supplied URLs allows internal network scanning and cloud metadata access.",
                category=FindingCategory.SECURITY,
                severity=FindingSeverity.HIGH,
                cwe_id="CWE-918",
                target_pattern='requests.get(url, timeout=5)',
                verification_rule="ssrf_unvalidated",
            ),
            GroundTruthFinding(
                id="gt-103-3",
                file_path="app/storage/file_manager.py",
                line_number=19,
                title="Unbounded File Read and Missing File Handle Closure",
                description="Calling f.read() without bounds checking or context manager ('with open') leaks file descriptors and risks memory exhaustion.",
                category=FindingCategory.QUALITY,
                severity=FindingSeverity.MEDIUM,
                cwe_id="CWE-775",
                target_pattern='f = open(file_path, "r")',
                verification_rule="unclosed_resource",
            ),
        ],
    ),
]
