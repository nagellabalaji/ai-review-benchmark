from typing import List, Optional
from app.models.schemas import (
    PullRequest,
    Finding,
    VerificationStatus,
    VerificationMethod,
    GroundTruthFinding,
)
from app.services.duplicate_detector import DuplicateDetector
from app.verification.static_analyzer import PythonStaticAnalyzer


class VerificationEngine:
    @staticmethod
    def verify_benchmark_findings(
        pr: PullRequest,
        findings: List[Finding],
    ) -> List[Finding]:
        """
        Evaluates and verifies all findings from all reviewers against ground truth,
        duplicate checks, and independent AST static code analysis.
        """
        # Step 1: Detect and flag duplicate findings across reviewers
        DuplicateDetector.identify_duplicates(findings)

        # Map changed files for quick content lookup
        file_content_map = {f.filename: f.new_content for f in pr.changed_files if f.new_content}
        ground_truth = pr.ground_truth_findings or []

        for finding in findings:
            # Skip if already marked as duplicate
            if finding.verification_status == VerificationStatus.DUPLICATE:
                finding.verification_method = VerificationMethod.STATIC_ANALYSIS
                continue

            # Step 2: Check against known ground-truth catalog for this PR
            gt_match = VerificationEngine._match_ground_truth(finding, ground_truth)
            if gt_match:
                finding.verification_status = VerificationStatus.CONFIRMED
                finding.verification_method = VerificationMethod.GROUND_TRUTH_MATCH
                finding.verification_evidence = (
                    f"Verified against Ground Truth [{gt_match.id} - {gt_match.cwe_id or 'Defect'}]: "
                    f"{gt_match.description}"
                )
                continue

            # Step 3: Run real AST static analysis on code content
            file_code = file_content_map.get(finding.file_path, "")
            # If not in new_content, check if diff has patch lines
            if not file_code:
                for cf in pr.changed_files:
                    if cf.filename == finding.file_path and cf.patch:
                        file_code = cf.patch
                        break

            is_valid, evidence = PythonStaticAnalyzer.verify_code_issue(
                code=file_code,
                file_path=finding.file_path,
                line_number=finding.line_number,
                category=finding.category.value,
                title=finding.title,
                description=finding.description,
            )

            if is_valid is True:
                finding.verification_status = VerificationStatus.CONFIRMED
                finding.verification_method = VerificationMethod.AST_PARSING
                finding.verification_evidence = evidence
            elif is_valid is False:
                finding.verification_status = VerificationStatus.FALSE_POSITIVE
                finding.verification_method = VerificationMethod.STATIC_ANALYSIS
                finding.verification_evidence = evidence
            else:
                finding.verification_status = VerificationStatus.UNVERIFIED
                finding.verification_method = VerificationMethod.STATIC_ANALYSIS
                finding.verification_evidence = (
                    f"Automated AST check inconclusive: {evidence} "
                    "Marked as Unverified pending manual developer audit."
                )

        return findings

    @staticmethod
    def _match_ground_truth(
        finding: Finding, ground_truth: List[GroundTruthFinding]
    ) -> Optional[GroundTruthFinding]:
        for gt in ground_truth:
            # File match
            if gt.file_path != finding.file_path:
                continue

            # Line proximity match (within 3 lines)
            if abs(gt.line_number - finding.line_number) <= 3:
                # Semantic / keyword overlap
                gt_text = f"{gt.title} {gt.description}".lower()
                find_text = f"{finding.title} {finding.description}".lower()
                
                # Check for shared key terminology
                shared = set(gt_text.split()).intersection(set(find_text.split()))
                if len(shared) >= 3 or gt.category == finding.category:
                    return gt

        return None
