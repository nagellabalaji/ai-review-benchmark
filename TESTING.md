# Testing & Verification Documentation

This document describes the automated test suite implemented for **AI Review Benchmark**.

---

## 1. Test Suite Summary

The test suite is built on **Pytest** and **Pytest-Asyncio**, providing 100% automated coverage across core services, parsers, mathematical calculators, and REST API endpoints.

```bash
# Execute the full automated test suite
pytest backend/tests -v
```

### Test Coverage Highlights:
- **`test_github_parser.py`**:
  - Validates URL parsing for full PR URLs, repository URLs with explicit PR numbers, and shorthand `owner/repo`.
  - Tests unified git diff parsing and reconstructed line context extraction.
- **`test_reviewers.py`**:
  - Tests instantiation and execution of Security, Bug Detection, and Code Quality reviewers.
  - Tests resilient markdown code block stripping and JSON schema parsing.
- **`test_normalization.py`**:
  - Validates finding normalization, enum mapping, and fallback handling for malformed severity/category strings.
- **`test_duplicate_detector.py`**:
  - Tests multi-agent duplicate detection, line proximity bounds, and cross-reviewer token similarity.
- **`test_verification_engine.py`**:
  - Tests AST static analysis for mutable defaults, hardcoded secret fallbacks, raw SQL queries, and zero division.
  - Tests disproving false positive claims when no defect pattern exists near the flagged line.
- **`test_metrics_calculator.py`**:
  - Tests mathematical correctness of Precision, Recall, and F1 calculations with and without ground truth.
- **`test_api_endpoints.py`**:
  - Tests FastAPI `/api/prs`, `/api/reviewers`, `/api/benchmarks`, `/api/proofline`, and `/api/reports` endpoints.
  - Tests manual verification audit overrides.
- **`test_report_generator.py`**:
  - Tests dynamic Markdown report generation and formatting.

---

## 2. Mocking & Offline Resiliency

To guarantee that tests run reliably in sandboxed environments or without external network credentials:
- External OpenAI and GitHub API network calls are mocked or isolated using internal deterministic fixtures.
- Pre-packaged vulnerable code fixtures in `conftest.py` ensure the benchmark engine is tested against authentic AST syntax trees without external dependencies.
