import re
import json
import time
import uuid
from abc import ABC, abstractmethod
from typing import List, Tuple, Dict, Any, Optional
from app.models.schemas import (
    PullRequest,
    Finding,
    FindingSeverity,
    FindingCategory,
    VerificationStatus,
    ReviewerConfig,
)


DEFAULT_REVIEWER_CONFIGS = [
    ReviewerConfig(
        id="security",
        name="Security Reviewer",
        role_description="Specialized in detecting security vulnerabilities, unsafe input handling, injection attacks, authentication flaws, and exposed credentials.",
        focus_areas=[
            "OWASP Top 10 & CWE classification",
            "SQL Injection, Command Injection & SSRF",
            "Hardcoded secrets and insecure credential storage",
            "Authentication, token verification, and session management",
            "Path traversal and unsafe file access",
        ],
        system_prompt=(
            "You are a Principal Security Engineer and AppSec Reviewer. Your role is strictly to identify "
            "security vulnerabilities, insecure data handling, cryptographic weaknesses, and authentication flaws. "
            "Do NOT report trivial style suggestions or general formatting. Focus on high-impact security risks. "
            "Output your findings strictly as a JSON array of objects with the required schema."
        ),
        model_name="gpt-4o",
        temperature=0.0,
        enabled=True,
        color="#ef4444",
    ),
    ReviewerConfig(
        id="bug-detection",
        name="Bug Detection Reviewer",
        role_description="Specialized in catching logical bugs, off-by-one errors, edge case crashes, race conditions, and unhandled runtime exceptions.",
        focus_areas=[
            "Logical errors and inverted conditionals",
            "Unhandled runtime exceptions (ZeroDivision, KeyError, NoneType)",
            "Mutable default arguments in Python functions",
            "Floating point inaccuracies in monetary or precision operations",
            "Boundary and edge case oversights",
        ],
        system_prompt=(
            "You are a Staff Quality & Reliability Engineer. Your role is to catch software bugs, logical defects, "
            "unhandled runtime edge cases, null dereferences, and state corruption. "
            "Do not focus on stylistic preferences. Provide clear reproduction steps or proof of how the bug manifests. "
            "Output your findings strictly as a JSON array of objects with the required schema."
        ),
        model_name="gpt-4o",
        temperature=0.1,
        enabled=True,
        color="#f59e0b",
    ),
    ReviewerConfig(
        id="code-quality",
        name="Code Quality Reviewer",
        role_description="Specialized in software maintainability, cognitive complexity, code duplication, resource leaks, and performance bottlenecks.",
        focus_areas=[
            "Cognitive and cyclomatic complexity reduction",
            "Resource leaks (unclosed sockets, file descriptors, connections)",
            "Code duplication and anti-patterns",
            "Inappropriate use of print statements in production code",
            "Missing type annotations and API contract clarity",
        ],
        system_prompt=(
            "You are a Lead Software Architect. Your role is to analyze maintainability, code smell, architectural integrity, "
            "resource management, and performance efficiency. Flag unclosed file handles, excessive nesting, improper logging, "
            "and duplicate logic. Output your findings strictly as a JSON array of objects with the required schema."
        ),
        model_name="gpt-4o",
        temperature=0.2,
        enabled=True,
        color="#3b82f6",
    ),
]


class BaseReviewer(ABC):
    def __init__(self, config: ReviewerConfig):
        self.config = config

    @abstractmethod
    async def review(self, pr: PullRequest, benchmark_run_id: str, force_simulation: bool = False) -> Tuple[List[Finding], float]:
        """
        Executes code review on pull request and returns (findings, execution_time_seconds).
        """
        pass

    def build_review_prompt(self, pr: PullRequest) -> str:
        prompt = f"""Review the following Pull Request changes:
Title: {pr.title}
Repository: {pr.repo_owner}/{pr.repo_name}
PR #{pr.pr_number}

Description:
{pr.description}

Changed Files Summary:
"""
        for f in pr.changed_files:
            prompt += f"- {f.filename} ({f.status}, +{f.additions}/-{f.deletions})\n"

        prompt += f"""
Unified Diff:
```diff
{pr.diff_content[:12000]}
```

Provide your review findings strictly as a JSON array of objects.
Each object must have the following keys:
- file_path: (string) path of the file where the issue occurs
- line_number: (integer) the line number of the issue
- title: (string) short descriptive title
- description: (string) detailed explanation of why this is an issue
- severity: (string) "critical", "high", "medium", "low", or "info"
- category: (string) "security", "bug", "quality", "performance", or "style"
- suggested_fix: (string) actionable recommendation or replacement code
- confidence: (float) number between 0.1 and 1.0
"""
        return prompt

    def normalize_findings(
        self, raw_items: List[Dict[str, Any]], benchmark_run_id: str, pr: PullRequest
    ) -> List[Finding]:
        normalized: List[Finding] = []
        for item in raw_items:
            try:
                finding_id = f"find-{uuid.uuid4().hex[:8]}"
                raw_sev = str(item.get("severity", "medium")).lower()
                sev = (
                    FindingSeverity(raw_sev)
                    if raw_sev in [s.value for s in FindingSeverity]
                    else FindingSeverity.MEDIUM
                )

                raw_cat = str(item.get("category", "quality")).lower()
                cat = (
                    FindingCategory(raw_cat)
                    if raw_cat in [c.value for c in FindingCategory]
                    else FindingCategory.QUALITY
                )

                line_num = int(item.get("line_number", 1))
                file_path = str(item.get("file_path", ""))

                # Attempt to extract snippet from pr changed_files
                snippet = None
                for cf in pr.changed_files:
                    if cf.filename == file_path and cf.new_content:
                        from app.utils.diff_parser import DiffParser
                        ctx = DiffParser.extract_line_context(cf.new_content, line_num)
                        snippet = ctx.get("snippet")
                        break

                finding = Finding(
                    id=finding_id,
                    benchmark_run_id=benchmark_run_id,
                    reviewer_id=self.config.id,
                    reviewer_name=self.config.name,
                    file_path=file_path,
                    line_number=line_num,
                    code_snippet=snippet,
                    title=str(item.get("title", "Code Review Finding")),
                    description=str(item.get("description", "")),
                    severity=sev,
                    category=cat,
                    suggested_fix=item.get("suggested_fix"),
                    confidence=float(item.get("confidence", 0.8)),
                    verification_status=VerificationStatus.UNVERIFIED,
                    raw_response=item,
                )
                normalized.append(finding)
            except Exception as e:
                print(f"[Reviewer {self.config.id}] Failed to parse finding: {e}")
                continue
        return normalized

    @staticmethod
    def extract_json_payload(raw_text: str) -> List[Dict[str, Any]]:
        """
        Robustly extracts JSON array from LLM responses even if wrapped in markdown backticks.
        """
        cleaned = raw_text.strip()
        # Remove ```json and ``` code fences if present
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```[a-zA-Z]*\n?", "", cleaned)
            cleaned = re.sub(r"\n?```$", "", cleaned)
            cleaned = cleaned.strip()

        # Find first '[' and last ']'
        start = cleaned.find("[")
        end = cleaned.rfind("]")
        if start != -1 and end != -1 and end > start:
            json_substr = cleaned[start : end + 1]
            try:
                data = json.loads(json_substr)
                if isinstance(data, list):
                    return data
            except json.JSONDecodeError:
                pass

        # Try parsing whole text
        try:
            data = json.loads(cleaned)
            if isinstance(data, list):
                return data
            if isinstance(data, dict) and "findings" in data and isinstance(data["findings"], list):
                return data["findings"]
        except Exception:
            pass

        return []
