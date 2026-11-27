# AI Review Benchmark 🚀

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.3-61dafb.svg?logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178c6.svg?logo=typescript&logoColor=white)](https://www.typescriptlang.org)
[![TailwindCSS](https://img.shields.io/badge/TailwindCSS-3.4-38bdf8.svg?logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![Pytest](https://img.shields.io/badge/Tests-27%20Passed-brightgreen.svg?logo=pytest&logoColor=white)](https://pytest.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Software Engineering Internship Application Project for Proofline**  
> An empirical benchmarking platform that evaluates multiple AI code reviewers against identical GitHub pull requests with **independent AST Ground Truth verification**.

---

## 📌 Executive Summary & Objective

Modern development teams are bombarded with AI code review tools, each claiming superior defect detection. However, blindly trusting AI review suggestions introduces high false-positive rates, review fatigue, and missed vulnerabilities.

**AI Review Benchmark** solves this by:
1. Running multiple specialized AI reviewers against **identical** GitHub pull request changes.
2. Collecting and cross-comparing findings across **Security**, **Bug Detection**, and **Code Quality** personas.
3. **Never blindly trusting AI output**: Rigorously verifying every finding using **Python Abstract Syntax Tree (AST) static analysis**, established ground truth defect catalogs, and cross-reviewer duplicate detection.
4. Computing defensible, empirical metrics: **Precision**, **Recall** (where ground truth exists), **F1 Score**, and **Latency**.
5. Demonstrating **Proofline reviewing this project's own code** with an authentic feedback-decision tracking ledger.

---

## 📸 Key Features & Architecture

### 1. Multi-Reviewer Ensemble Architecture
Evaluates pull requests across three independent reviewer configurations:
- **Security Reviewer**: Identifies OWASP Top 10 vulnerabilities (CWE-89 SQLi, CWE-798 Hardcoded Secrets, CWE-347 JWT algorithm bypass, CWE-22 Path Traversal).
- **Bug Detection Reviewer**: Identifies runtime failure edge cases (ZeroDivisionError, mutable default arguments, logical condition inversions, precision flaws).
- **Code Quality Reviewer**: Evaluates cognitive complexity, unclosed file descriptors/resource leaks, and production logging hygiene.

### 2. Ground Truth Verification Engine (Core Value)
Does **not** label a finding as confirmed without verifiable code evidence:
- **Abstract Syntax Tree (AST) Parsing**: Inspects Python AST nodes (e.g. `ast.JoinedStr` in raw SQL queries, `ast.List` in default arguments, unvalidated `ast.Div` operations).
- **Cross-Reviewer Duplicate Detection**: Groups semantic duplicates based on file paths, line proximity (<= 3 lines), and token similarity.
- **Manual Audit Overrides**: Human developers can audit findings, supply rationale notes, and trigger instantaneous live metric recalculation.

### 3. Proofline Self-Review
Evaluates the benchmark codebase itself using Proofline rules, tracking:
- Proofline suggestion and target line.
- Human engineering decision (**ACCEPTED** vs **REJECTED**).
- Technical trade-off rationale.
- Implemented code refactorings and validation proofs.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Tailwind CSS, Recharts, Lucide Icons, Vite |
| **Backend** | Python 3.11+, FastAPI, Pydantic v2, Uvicorn, HTTPX |
| **Verification** | Python `ast` engine, Regex rule matcher, Duplicate detector |
| **Testing** | Pytest, Pytest-Asyncio, Starlette TestClient (27 unit & integration tests) |
| **DevOps** | Docker multi-stage build, Docker Compose, Git |

---

## 🚀 Quickstart & Installation

### Option A: Local Quickstart (Recommended)

#### 1. Clone & Set Up Backend
```bash
# Clone the repository
git clone https://github.com/proofline/ai-review-benchmark.git
cd ai-review-benchmark

# Create and activate virtual environment
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install backend dependencies
pip install -r backend/requirements.txt
```

#### 2. Set Up Frontend
```bash
cd frontend
npm install
npm run build
cd ..
```

#### 3. Run the Application
```bash
# Run with python (serves API and compiled UI on http://localhost:8000)
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```
Open your browser to: **`http://localhost:8000`**

---

### Option B: Docker Compose
```bash
docker-compose up --build
```
Access the application at **`http://localhost:8000`**.

---

## 🧪 Running the Pytest Suite

The project includes 27 comprehensive automated tests covering GitHub parsing, LLM JSON extraction, AST verification, duplicate detection, metrics math, and REST endpoints:

```bash
# Run full test suite
pytest backend/tests -v
```

---

## 📊 Benchmark Leaderboard Sample

Evaluated on **Curated PR #101** (*JWT Authentication & User Lookup API*):

| Reviewer Model | Findings | Confirmed | False Positives | Duplicates | Precision | Recall | F1 Score | Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Security Reviewer** | 4 | 3 | 1 | 0 | **75.0%** | **50.0%** | **0.60** | 0.40s |
| **Bug Detection Reviewer** | 3 | 2 | 0 | 1 | **100.0%** | **33.3%** | **0.50** | 0.40s |
| **Code Quality Reviewer** | 4 | 2 | 1 | 1 | **66.7%** | **33.3%** | **0.44** | 0.40s |

---

## 📁 Repository Structure

```
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app & static asset router
│   │   ├── core/                # Config & persistent database store
│   │   ├── models/              # Pydantic schemas (PR, Finding, Metrics)
│   │   ├── api/                 # REST endpoints (PRs, Reviewers, Benchmarks, Reports)
│   │   ├── services/            # GitHub service, benchmark engine, duplicate detector
│   │   ├── reviewers/           # Security, Bug & Quality reviewer personas & LLM client
│   │   ├── verification/        # Python AST static analyzer & verification engine
│   │   └── datasets/            # Curated PRs & Proofline self-review seed
│   ├── tests/                   # 27 automated Pytest test cases
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/          # StatCards, Badges, CodeViewer, Recharts
│   │   ├── pages/               # 7 interactive platform pages
│   │   └── services/            # Type-safe API client
│   └── package.json
├── reports/
│   ├── benchmark_report.md      # Auto-generated exportable Markdown report
│   └── proofline_feedback.md    # Proofline self-review tracking ledger
├── Dockerfile
├── docker-compose.yml
├── ARCHITECTURE.md              # In-depth system design & AST verification docs
├── BENCHMARK_METHODOLOGY.md     # Measurement science, formulas & threat to validity
├── TESTING.md                   # Pytest strategy & mocked fixtures
├── PR_DESCRIPTION.md            # Professional GitHub Pull Request text
└── DEMO_GUIDE.md                # 2-minute video presentation script
```

---

## 📄 License
MIT License. Created for the Proofline Software Engineering Internship application.
