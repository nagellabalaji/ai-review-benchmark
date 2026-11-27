# Benchmark Methodology & Measurement Science

This document describes the empirical principles, metric formulations, and experimental controls governing the **AI Review Benchmark** platform.

---

## 1. Experimental Controls

To ensure scientific reproducibility and objective comparison across AI reviewers:
1. **Identical Code Change Distribution**: Every reviewer model is provided with the exact same unified git diff and changed files.
2. **Deterministic Evaluation Mode**: Default temperature parameters are kept low (0.0 to 0.2) to minimize stochastic drift between runs.
3. **No Hallucinated Confirmed Status**: A finding is **never** confirmed without either:
   - An exact match against an established defect catalog baseline, or
   - An independent Abstract Syntax Tree (AST) proof verifying the defect exists in code.

---

## 2. Mathematical Metric Formulations

### 2.1 Precision
Precision measures the proportion of reported issues that represent genuine code flaws:
$$\text{Precision} = \frac{\text{True Positives (Confirmed)}}{\text{True Positives (Confirmed)} + \text{False Positives}}$$

If a reviewer produces no confirmed or false positive findings (or only unverified comments), Precision is recorded as `0.0` or evaluated conditionally.

### 2.2 Recall
Recall measures the proportion of actual known defects caught by the reviewer:
$$\text{Recall} = \frac{|\text{Caught Ground Truth Defects}|}{|\text{Total Ground Truth Defects in PR}|}$$

> **Critical Measurement Integrity Rule:**  
> When evaluating an arbitrary public pull request that lacks established human ground truth annotations, Recall is explicitly reported as `None` (rendered as `N/A` on the dashboard). Defaulting unmeasured recall to `0.0` is mathematically dishonest and distorts comparative rankings.

### 2.3 F1 Score
The harmonic mean of Precision and Recall:
$$F_1 = 2 \cdot \frac{\text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$

### 2.4 Duplicate Ratio
Measures the redundancy between reviewers:
$$\text{Duplicate Ratio} = \frac{\text{Duplicate Findings}}{\text{Total Findings}}$$

---

## 3. Ground Truth Dataset Curation

The platform includes three curated benchmark pull requests containing deliberate vulnerabilities and defects across diverse software domains:

1. **Curated PR #101: Authentication & User Lookup API**
   - **CWE-798**: Hardcoded JWT secret fallback (`JWT_SECRET = os.getenv("...", "hardcoded-...")`).
   - **CWE-665**: Mutable default argument in Python function definition (`permissions=[]`).
   - **CWE-347**: None algorithm verification bypass (`if alg == "none"`).
   - **CWE-670**: Inverted expiration timestamp condition (`if time.time() < exp: raise TokenExpired`).
   - **CWE-89**: SQL injection via unparameterized f-string query (`SELECT ... WHERE username = '{username}'`).
   - **CWE-1061**: Production use of `print()` instead of structured logging.

2. **Curated PR #102: Payment Checkout & Bill Splitting**
   - **CWE-532**: Plaintext credit card PAN logging (PCI-DSS violation).
   - **CWE-682**: Floating-point precision error in monetary fee calculations.
   - **CWE-369**: Unhandled `ZeroDivisionError` when splitting bills among 0 participants.

3. **Curated PR #103: File Storage & Remote Fetcher**
   - **CWE-22**: Path traversal via unsanitized filename concatenation in `os.path.join`.
   - **CWE-918**: Server-Side Request Forgery (SSRF) via arbitrary `requests.get(url)`.
   - **CWE-775**: Unclosed file handle and memory exhaustion on unbounded file reads.
