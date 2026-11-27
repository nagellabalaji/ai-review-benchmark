# Architecture & System Design Documentation

This document describes the architectural principles, data flow, and verification mechanics of **AI Review Benchmark**.

---

## 1. High-Level System Architecture

```
                  ┌────────────────────────────────────────┐
                  │          React Frontend (Vite)         │
                  │ Linear / GitHub Dark Developer Console │
                  └───────────────────┬────────────────────┘
                                      │ REST API / JSON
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
                            │ OpenAI / LLM    │    │ Python AST       │
                            │ Client & Sim    │    │ Static Analyzer  │
                            └─────────────────┘    └──────────────────┘
```

---

## 2. Component Breakdown

### 2.1 GitHub Pull Request Service (`backend/app/services/github_service.py`)
- Ingests PR identifiers formatted as full URLs (`https://github.com/owner/repo/pull/123`), repository URLs with explicit PR numbers, or shorthand `owner/repo#123`.
- Fetches PR metadata and unified diff patches using GitHub REST API v3.
- Parses unified diff hunks into structured `ChangedFile` models using regex boundary detection.
- Inspects rate-limiting headers (`X-RateLimit-Remaining`, `X-RateLimit-Reset`) and raises typed `GitHubRateLimitExceeded` exceptions.

### 2.2 Multi-Agent Reviewer Architecture (`backend/app/reviewers/`)
Reviewers share an abstract interface:
```python
class BaseReviewer(ABC):
    @abstractmethod
    async def review(self, pr: PullRequest, benchmark_run_id: str, force_simulation: bool) -> Tuple[List[Finding], float]:
        pass
```
- **Security Reviewer**: Conditioned with specialized OWASP Top 10 prompts to flag high-severity injection and authentication defects.
- **Bug Detection Reviewer**: Tuned for runtime defects (null pointer, off-by-one, zero-division, mutable arguments).
- **Code Quality Reviewer**: Evaluates cognitive complexity, unclosed file handles, print statements, and architectural smells.
- **JSON Payload Sanitizer**: Resilient parser that strips markdown code blocks (````json ... ````) and normalizes partial outputs into strict Pydantic schemas.

### 2.3 Ground Truth Verification Engine (`backend/app/verification/`)
Verification runs in a 3-step sequence:
1. **Duplicate Detection**: Cross-reviewer findings on the same file with line distance <= 3 lines and text similarity >= 0.35 are marked `DUPLICATE`.
2. **Ground Truth Catalog Matching**: If the PR has annotated ground truth defects, matches are marked `CONFIRMED` with `GROUND_TRUTH_MATCH` evidence.
3. **AST Static Code Analysis**: For unannotated PRs or non-catalog findings, the code is parsed into Python's Abstract Syntax Tree (`ast.parse`):
   - `ast.FunctionDef.args.defaults`: Confirms mutable default arguments (`ast.List`, `ast.Dict`).
   - `ast.JoinedStr`: Confirms SQL injection via raw f-strings in queries.
   - `ast.BinOp` with `ast.Div`: Confirms unvalidated division operations.
   - Regex matching confirms hardcoded secrets or disproves false positives when no secret pattern exists near the flagged line.

### 2.4 Metrics Calculation Engine (`backend/app/services/metrics_calculator.py`)
Calculates:
- **Precision**: `confirmed / (confirmed + false_positives)`
- **Recall**: `confirmed_ground_truth_matches / total_ground_truth_defects` (strictly when ground truth is annotated; reports `None` otherwise to avoid deceptive 0% scores).
- **F1 Score**: Harmonic mean of Precision and Recall.
- **Latency**: High-resolution execution time measured via `time.perf_counter()`.
