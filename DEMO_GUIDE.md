# 2-Minute Demo Recording Guide & Presentation Script

This guide provides an exact, second-by-second walkthrough script for recording an impactful, professional 2-minute video demo of **AI Review Benchmark** for the Proofline evaluation team.

---

## ⏱️ Video Script Walkthrough (120 Seconds Total)

### Part 1: Problem Statement & Introduction (0:00 - 0:25)
- **Screen View:** Dashboard Home (`http://localhost:8000`)
- **What to say:**
  > *"Hi everyone, I'm presenting **AI Review Benchmark**, a benchmarking platform built for my Software Engineering Internship application at Proofline. Today, engineering teams are inundated with AI code review tools. But how do we objectively measure which reviewer actually catches real defects versus hallucinating false positives? The core mission of this platform is to run multiple AI reviewers against identical pull requests and never blindly trust their output—rigorously verifying every finding with code evidence."*

### Part 2: Pull Request Ingestion & Multi-Reviewer Execution (0:25 - 0:50)
- **Screen View:** Navigate to **Pull Request Analysis** tab
- **What to do:**
  1. Show the GitHub PR ingestion input and highlight the pre-loaded curated PR catalog (e.g. PR #101: *JWT Auth & User Lookup*).
  2. Show the three reviewer configurations: **Security Reviewer**, **Bug Detection Reviewer**, and **Code Quality Reviewer**.
  3. Click **"Execute Benchmark (3 Reviewers)"** button.
- **What to say:**
  > *"Here on the Pull Request Analysis tab, we can ingest live GitHub pull requests or select curated benchmark PRs. Notice our three specialized reviewer personas: Security, Bug Detection, and Code Quality. When I click 'Execute Benchmark', all three reviewers analyze the exact same unified diff concurrently."*

### Part 3: Ground Truth Verification & Evidence Inspection (0:50 - 1:20)
- **Screen View:** Navigate to **Finding Verification** tab
- **What to do:**
  1. Point out the verification statuses: **CONFIRMED**, **FALSE POSITIVE**, **DUPLICATE**, and **UNVERIFIED**.
  2. Click on a Confirmed finding (e.g. *SQL Injection via Formatted String*) to show the code snippet and the **AST Verification Evidence** proof.
  3. Click **Audit** on a finding to demonstrate the manual override modal and show how human rationale notes are attached.
- **What to say:**
  > *"This is the heart of the platform: Ground Truth Verification. We don't just count comments. Our engine parses the code's Abstract Syntax Tree using Python's AST module to mathematically prove or disprove each finding. For instance, here the AST parser confirmed an unparameterized JoinedStr query inside sqlite3.execute. False positives are caught and disproved automatically, and cross-reviewer duplicates are consolidated."*

### Part 4: Comparative Dashboard & Proofline Self-Review (1:20 - 1:50)
- **Screen View:** Navigate to **Reviewer Comparison** tab, then **Proofline Self-Review** tab
- **What to do:**
  1. Show the comparison bar chart, multidimensional capability radar, Precision, Recall, and F1 score leaderboard.
  2. Switch to **Proofline Self-Review** tab.
  3. Highlight the decision ledger showing **Accepted** vs **Rejected** decisions, technical trade-off reasoning, and implemented code refactorings.
- **What to say:**
  > *"On the Reviewer Comparison dashboard, we visualize precision, recall, and execution latency side-by-side. Notice that unannotated PRs report recall as 'N/A' rather than 0% to prevent metric distortion. Finally, here is our dedicated Proofline Self-Review section: we deployed Proofline to evaluate this benchmark's own architecture, documenting accepted versus rejected suggestions with clear trade-off rationale and validation proofs."*

### Part 5: Reports Export & Wrap-up (1:50 - 2:00)
- **Screen View:** Navigate to **Benchmark Reports** tab
- **What to do:**
  1. Click **"Download .md"** or show the auto-generated markdown report.
- **What to say:**
  > *"All benchmark results export into a comprehensive, reproducible Markdown report. The entire project is backed by 27 automated Pytest tests and is production-ready. Thank you!"*

---

## 🎥 Recording Checklist
- [ ] Backend running on `http://localhost:8000` with initial benchmark loaded.
- [ ] Browser set to 1080p (1920x1080) at 100% zoom.
- [ ] Dark mode active for clean visual appeal.
- [ ] Audio clear with minimal background noise.
