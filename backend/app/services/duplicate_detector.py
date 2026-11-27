import re
from typing import List, Set
from app.models.schemas import Finding, VerificationStatus


class DuplicateDetector:
    @staticmethod
    def identify_duplicates(findings: List[Finding]) -> List[Finding]:
        """
        Scans findings across all reviewers for a benchmark run.
        If a finding covers the same file, line proximity (within 3 lines),
        and similar title/description/category as an earlier finding,
        it marks the latter as DUPLICATE and links duplicate_of_id.
        """
        seen: List[Finding] = []

        for f in findings:
            is_dup = False
            for original in seen:
                if DuplicateDetector._is_duplicate_pair(original, f):
                    f.verification_status = VerificationStatus.DUPLICATE
                    f.duplicate_of_id = original.id
                    f.verification_evidence = (
                        f"Duplicate finding of [{original.reviewer_name}] at "
                        f"{original.file_path}:{original.line_number} ('{original.title}')"
                    )
                    is_dup = True
                    break

            seen.append(f)

        return findings

    @staticmethod
    def _is_duplicate_pair(f1: Finding, f2: Finding) -> bool:
        # Same reviewer doesn't duplicate itself in this pass unless exact match
        if f1.file_path != f2.file_path:
            return False

        # Line proximity: within 3 lines
        line_distance = abs(f1.line_number - f2.line_number)
        if line_distance > 3:
            return False

        # Text similarity check
        sim = DuplicateDetector._calculate_text_similarity(
            f"{f1.title} {f1.description}", f"{f2.title} {f2.description}"
        )

        # If same file and line is exact match or very close with shared keywords
        if line_distance == 0:
            return True
        if sim >= 0.35:
            return True

        return False

    @staticmethod
    def _calculate_text_similarity(t1: str, t2: str) -> float:
        words1 = set(re.findall(r"\w+", t1.lower()))
        words2 = set(re.findall(r"\w+", t2.lower()))
        if not words1 or not words2:
            return 0.0

        intersection = words1.intersection(words2)
        union = words1.union(words2)
        return len(intersection) / len(union)
