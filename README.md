# AI Review Benchmark 🚀

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.3-61dafb.svg?logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178c6.svg?logo=typescript&logoColor=white)](https://www.typescriptlang.org)
[![TailwindCSS](https://img.shields.io/badge/TailwindCSS-3.4-38bdf8.svg?logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![Pytest](https://img.shields.io/badge/Tests-37%20Passed-brightgreen.svg?logo=pytest&logoColor=white)](https://pytest.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Software Engineering Internship Application Project for Proofline**  
> An empirical benchmarking platform that evaluates multiple AI code reviewers against identical GitHub pull requests with **independent Abstract Syntax Tree (AST) Ground Truth verification and dynamic test execution**.

---

## 📌 1. Project Overview & Objective

Engineering teams face an explosion of AI code review tools, each promising automated bug detection. However, blindly trusting AI review suggestions introduces high false-positive rates, review fatigue, and undetected vulnerabilities.

**AI Review Benchmark** provides an objective, scientific framework to evaluate AI reviewers:
1. Runs multiple specialized AI reviewers against **identical** GitHub pull request changes.
2. Collects and compares findings across independent configurations: **Security**, **Bug Detection**, and **Code Quality**.
3. **Never blindly trusts AI output**: Rigorously evaluates every finding using **Python Abstract Syntax Tree (AST) static analysis**, **automated dynamic micro-tests**, established ground-truth catalogs, and cross-reviewer duplicate detection.
4. Computes empirical, defensible metrics: **Precision**, **Recall** (strictly when ground-truth exists), **F1 Score**, **False Negatives**, and **Execution Latency**.
5. Demonstrates **Proofline reviewing this project's own codebase** with an authentic feedback-decision tracking ledger.

---

## 🏗️ 2. Architecture & System Design

```
                  ┌────────────────────────────────────────┐
                  │       React 18 + TypeScript UI         │
                  │   Linear Dark Aesthetic • Recharts     │
                  └───────────────────┬────────────────────┘
                                      │ REST APIs / JSON
                                      ▼
                  ┌────────────────────────────────────────┐
                  │            FastAPI Backend             │
                  │      Router • Middleware • Schemas     │
                  └──────────┬─────────────────┬───────────┘
                             │                 │
              ┌──────────────┴───────┐         └──────────────┐
              ▼                      ▼                        ▼
     ┌─────────────────┐    ┌─────────────────┐    ┌──────────────────┐
     │  GitHub Service │    │ Reviewer Engine │    │ Verification     │
     │  REST & Diffs   │    │  Multi-Persona  │    │ Engine           │
     └─────────────────┘    └────────┬────────┘    └────────┬─────────┘
                                     │                      │
                                     ▼                      ▼
                            ┌─────────────────┐    ┌──────────────────┐
                            │ OpenAI / LLM    │    │ Python AST &     │
                            │ Client & Sim    │    │ Dynamic Tests    │
                            └─────────────────┘    └──────────────────┘
```

### Core Architecture Components
- **GitHub Ingestion Service** (`backend/app/services/github_service.py`): Ingests PRs by URL, repo+PR number, or shorthand, inspecting rate-limit headers (`X-RateLimit-Remaining`, `X-RateLimit-Reset`).
- **Unified Diff Parser** (`backend/app/utils/diff_parser.py`): Reconstructs changed file content, line numbers, and surrounding context.
- **Independent AI Reviewers** (`backend/app/reviewers/`):
  - **Security Reviewer**: Specializes in OWASP Top 10 vulnerabilities (CWE-89 SQLi, CWE-798 Hardcoded Secrets, CWE-347 JWT algorithm bypass, CWE-22 Path Traversal).
  - **Bug Detection Reviewer**: Specializes in runtime failures (ZeroDivisionError, mutable default arguments, inverted logic, precision flaws).
  - **Code Quality Reviewer**: Specializes in maintainability, cognitive complexity, and unclosed file descriptor leaks.
- **Ground Truth Verification Engine** (`backend/app/verification/engine.py`): Evaluates findings using Python's `ast` module and targeted dynamic validation tests (`test_runner.py`).
- **Duplicate Detector** (`backend/app/services/duplicate_detector.py`): Consolidates overlapping findings across reviewers (line proximity <= 3, token similarity >= 0.35).
- **Metrics Calculator** (`backend/app/services/metrics_calculator.py`): Computes True Positives, False Positives, False Negatives, Precision, Recall, and F1.

---

## 🛠️ 3. Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Tailwind CSS, Recharts, Lucide Icons, Vite |
| **Backend** | Python 3.11+, FastAPI, Pydantic v2, Uvicorn, HTTPX |
| **Verification** | Python `ast` engine, `DynamicTestRunner`, Regex analyzer, Duplicate detector |
| **Testing** | Pytest, Pytest-Asyncio, Starlette TestClient (37 automated tests) |
| **DevOps** | Docker multi-stage build, Docker Compose, Git |

---

## ⚙️ 4. Environment Variables

Create a `.env` file in the root directory (see `.env.example`):

```bash
# OpenAI API Key for live model calls (optional - offline deterministic simulation engine active by default)
OPENAI_API_KEY=

# OpenAI Model identifier (defaults to gpt-4o)
OPENAI_MODEL=gpt-4o

# GitHub Personal Access Token (PAT) for high rate-limits (5,000 req/hr)
GITHUB_TOKEN=

# Execution mode: "auto", "live", or "simulation"
EXECUTION_MODE=auto

# Server configuration
PORT=8000
HOST=0.0.0.0
```

---

## 🚀 5. Running the Application

### Option A: Local Execution (Single Command Serves Frontend + Backend)

```bash
# 1. Activate virtual environment
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (CMD):
.\venv\Scripts\activate.bat
# macOS/Linux:
source venv/bin/activate

# 2. Run FastAPI server (serves REST API and compiled React frontend)
# Windows (PowerShell):
$env:PYTHONPATH="backend"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# macOS / Linux:
PYTHONPATH=backend python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
Open your browser to: **`http://localhost:8000`**  
FastAPI Interactive Swagger Docs: **`http://localhost:8000/docs`**

### Option B: Docker Compose

```bash
docker-compose up --build
```
Access the application at **`http://localhost:8000`**.

---

## 🧪 6. Running the Automated Test Suite

The project includes **37 comprehensive automated tests** with 100% pass rate:

```bash
# Run the complete test suite
pytest backend/tests -v
```

### Coverage Breakdown:
- `test_api_endpoints.py`: Tests all 16 REST API endpoints including 200, 400, 404, and validation error paths.
- `test_verification_engine.py`: Tests AST static analysis, dynamic test execution, and false positive disproval.
- `test_metrics_calculator.py`: Tests mathematical calculations of Precision, Recall, F1, and False Negatives.
- `test_duplicate_detector.py`: Tests cross-reviewer duplicate detection and line proximity bounding.
- `test_github_parser.py`: Tests PR URL parsing and unified diff hunk reconstruction.
- `test_reviewers.py`: Tests independent reviewer execution and resilient JSON parsing from markdown code fences.

---

## 📊 7. Interpreting Benchmark Metrics

| Metric | Formulation | Scientific Interpretation |
| :--- | :---: | :--- |
| **True Positives (TP)** | Confirmed Findings | Findings verified to represent genuine code defects via AST analysis, dynamic tests, or ground-truth match. |
| **False Positives (FP)** | Disproven Findings | Findings where alleged defects do not exist in code (disproven by AST analysis or syntax checks). |
| **False Negatives (FN)** | Ground Truth - Caught | Known ground-truth defects that an AI reviewer completely missed. |
| **Precision** | $\frac{\text{TP}}{\text{TP} + \text{FP}}$ | The proportion of reported findings that are actually correct. High precision means low developer review fatigue. |
| **Recall** | $\frac{\text{TP}}{\text{TP} + \text{FN}}$ | The proportion of total actual bugs caught by the reviewer. |
| **F1 Score** | $2 \cdot \frac{P \cdot R}{P + R}$ | The harmonic mean balancing precision and recall. |
| **Execution Latency** | Time in seconds | End-to-end inference and normalization duration. |

> **Critical Measurement Integrity Notice:**  
> When evaluating an arbitrary public pull request that lacks established human ground truth annotations, Recall and False Negatives are explicitly reported as `None` (rendered as `N/A` on the dashboard). Defaulting unmeasured recall to `0.0` is mathematically dishonest and distorts rankings.

---

## 🔬 8. Demonstration Dataset vs. Real Benchmark Results

To prevent ambiguity between sample test cases and live evaluations, the platform clearly distinguishes datasets:
- **Demonstration Benchmark PRs (`is_demonstration: true`)**:
  - **Curated PR #101: JWT Auth & User Lookup**: Security vulnerabilities (SQLi, hardcoded secret, none alg bypass), logic bug (inverted expiration check), mutable default argument (`permissions=[]`), print statement logging.
  - **Curated PR #102: Payment Checkout & Bill Splitting**: Plaintext PAN logging (PCI-DSS violation), ZeroDivisionError on splitting bills, floating-point precision error in currency calculations.
  - **Curated PR #103: File Storage & Remote Fetcher**: Path traversal (CWE-22), Server-Side Request Forgery (CWE-918), unbounded in-memory file read, file descriptor leak.
- **External Real Pull Requests (`is_demonstration: false`)**:
  - Ingested directly from GitHub REST API.
  - Verified via AST static code analysis without biased ground-truth assumptions.

---

## 🛡️ 9. Proofline Self-Review

Proofline was deployed against this benchmark's own repository to evaluate our code:
1. **GitHub API Throttling & Rate-Limit Resiliency**: **ACCEPTED** — Added `GitHubRateLimitExceeded` handling with reset countdowns.
2. **Defensible Recall & F1 Calculation**: **ACCEPTED** — Prevented 0% recall distortion on unannotated PRs by returning `None`/`N/A`.
3. **AST Traversal Error Containment**: **ACCEPTED** — Isolated AST parsing with graceful `SyntaxError` handling.
4. **Resilient JSON Output Extraction**: **ACCEPTED** — Strips markdown triple-backtick fences before schema normalization.
5. **Proposal to Split Code Quality Reviewer**: **REJECTED** — Maintained standard 3-reviewer baseline to avoid token cost and latency inflation.
6. **Real-time Manual Audit Overrides**: **ACCEPTED** — Permitted human auditors to override status and input audit notes with live metric recalculation.

Detailed ledger available in [reports/proofline_feedback.md](file:///c:/Users/nagel/Desktop/New%20folder%20(2)/reports/proofline_feedback.md).

---

## ⚠️ 10. Limitations & Threats to Validity

1. **Static vs. Dynamic Analysis**: AST checks definitively prove syntactic and structural defects (e.g. mutable defaults, raw SQL queries, division operations), but cannot verify high-level business logic correctness without full runtime execution harnesses.
2. **LLM Stochasticity**: Live model invocations may exhibit slight variation across runs; default temperatures are kept low (0.0 - 0.2) to maintain reproducibility.
3. **Ground Truth Annotation Bias**: Ground-truth catalogs represent human-annotated defects. Real-world PRs without annotations report `has_ground_truth=False` to preserve measurement integrity.

---

## 📄 License
MIT License. Created for the Proofline Software Engineering Internship application.
