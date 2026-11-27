from enum import Enum
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime, timezone


class FindingSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class FindingCategory(str, Enum):
    SECURITY = "security"
    BUG = "bug"
    QUALITY = "quality"
    PERFORMANCE = "performance"
    STYLE = "style"


class VerificationStatus(str, Enum):
    CONFIRMED = "confirmed"
    FALSE_POSITIVE = "false_positive"
    UNVERIFIED = "unverified"
    DUPLICATE = "duplicate"


class VerificationMethod(str, Enum):
    STATIC_ANALYSIS = "static_analysis"
    AST_PARSING = "ast_parsing"
    TEST_EXECUTION = "test_execution"
    GROUND_TRUTH_MATCH = "ground_truth_match"
    MANUAL_REVIEW = "manual_review"


class ChangedFile(BaseModel):
    filename: str
    status: str = "modified"  # modified, added, removed
    additions: int = 0
    deletions: int = 0
    patch: str = ""
    old_content: Optional[str] = None
    new_content: Optional[str] = None


class GroundTruthFinding(BaseModel):
    id: str
    file_path: str
    line_number: int
    title: str
    description: str
    category: FindingCategory
    severity: FindingSeverity
    cwe_id: Optional[str] = None
    target_pattern: Optional[str] = None  # Substring or regex to match in code
    verification_rule: Optional[str] = None


class PullRequest(BaseModel):
    id: str
    repo_url: str
    repo_owner: str
    repo_name: str
    pr_number: int
    title: str
    description: str = ""
    author: str = "unknown"
    base_branch: str = "main"
    head_branch: str = "feature"
    diff_content: str = ""
    changed_files: List[ChangedFile] = []
    ground_truth_findings: List[GroundTruthFinding] = []
    is_demonstration: bool = False
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ReviewerConfig(BaseModel):
    id: str
    name: str
    role_description: str
    focus_areas: List[str]
    system_prompt: str
    model_name: str = "gpt-4o"
    temperature: float = 0.1
    enabled: bool = True
    color: str = "#3b82f6"


class Finding(BaseModel):
    id: str
    benchmark_run_id: str
    reviewer_id: str
    reviewer_name: str
    file_path: str
    line_number: int
    end_line: Optional[int] = None
    code_snippet: Optional[str] = None
    title: str
    description: str
    severity: FindingSeverity
    category: FindingCategory
    suggested_fix: Optional[str] = None
    confidence: float = 0.8
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    verification_evidence: Optional[str] = None
    verification_method: Optional[VerificationMethod] = None
    duplicate_of_id: Optional[str] = None
    manual_notes: Optional[str] = None
    raw_response: Optional[Dict[str, Any]] = None


class ReviewerMetrics(BaseModel):
    reviewer_id: str
    reviewer_name: str
    total_findings: int = 0
    confirmed_count: int = 0
    true_positive_count: int = 0
    false_positive_count: int = 0
    false_negative_count: Optional[int] = None
    duplicate_count: int = 0
    unverified_count: int = 0
    precision: float = 0.0  # confirmed / (confirmed + false_positives) if confirmed+fp > 0 else 0
    recall: Optional[float] = None  # None if no ground truth defined
    f1_score: Optional[float] = None
    execution_time_seconds: float = 0.0
    has_ground_truth: bool = False
    severity_breakdown: Dict[str, int] = Field(default_factory=dict)
    category_breakdown: Dict[str, int] = Field(default_factory=dict)


class BenchmarkOverallMetrics(BaseModel):
    total_reviewers: int = 0
    total_findings: int = 0
    total_confirmed: int = 0
    total_false_positives: int = 0
    total_duplicates: int = 0
    total_unverified: int = 0
    average_precision: float = 0.0
    average_recall: Optional[float] = None
    average_execution_time_seconds: float = 0.0
    fastest_reviewer: Optional[str] = None
    highest_precision_reviewer: Optional[str] = None


class BenchmarkRun(BaseModel):
    id: str
    pr_id: str
    repo_url: str
    pr_number: int
    pr_title: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    reviewers_executed: List[str]
    execution_times: Dict[str, float] = Field(default_factory=dict)
    findings: List[Finding] = Field(default_factory=list)
    reviewer_metrics: Dict[str, ReviewerMetrics] = Field(default_factory=dict)
    overall_metrics: BenchmarkOverallMetrics = Field(default_factory=BenchmarkOverallMetrics)
    ground_truth_count: int = 0
    is_demonstration: bool = False


class ProoflineFeedbackItem(BaseModel):
    id: str
    pr_or_commit: str
    file_path: str
    line_number: int
    category: str
    severity: str
    proofline_feedback: str
    decision: str  # "accepted" | "rejected"
    reasoning: str
    code_changes_made: str
    validation_results: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


# Request / Response Schemas
class PRFetchRequest(BaseModel):
    repo_url: str
    pr_number: Optional[int] = None
    pr_url: Optional[str] = None


class RunBenchmarkRequest(BaseModel):
    pr_id: Optional[str] = None
    repo_url: Optional[str] = None
    pr_number: Optional[int] = None
    pr_url: Optional[str] = None
    reviewer_ids: List[str] = ["security", "bug-detection", "code-quality"]
    force_simulation: bool = False


class VerificationUpdateRequest(BaseModel):
    verification_status: VerificationStatus
    manual_notes: Optional[str] = None
    verification_evidence: Optional[str] = None
