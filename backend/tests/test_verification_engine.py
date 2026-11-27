from app.models.schemas import Finding, FindingSeverity, FindingCategory, VerificationStatus, VerificationMethod
from app.verification.engine import VerificationEngine
from app.verification.static_analyzer import PythonStaticAnalyzer
from app.verification.test_runner import DynamicTestRunner


def test_dynamic_test_runner_validation():
    # 1. Test ZeroDivision reproduction
    passed, ev = DynamicTestRunner.run_targeted_validation_test(
        title="ZeroDivisionError",
        description="divide by zero error",
        file_path="checkout.py",
        code_context="return total / num_people",
    )
    assert passed is True
    assert "ZeroDivisionError" in ev

    # 2. Test Mutable Default state persistence
    passed_mut, ev_mut = DynamicTestRunner.run_targeted_validation_test(
        title="Mutable Default Parameter",
        description="permissions list defaults to []",
        file_path="jwt.py",
        code_context="def create_token(user, permissions=[]):",
    )
    assert passed_mut is True
    assert "mutable default" in ev_mut.lower()


def test_python_ast_static_analysis_mutable_default(sample_vulnerable_code):
    is_valid, evidence = PythonStaticAnalyzer.verify_code_issue(
        code=sample_vulnerable_code,
        file_path="app.py",
        line_number=6,
        category="bug",
        title="Mutable Default Argument",
        description="permissions=[] in function create_access_token",
    )
    assert is_valid is True
    assert "AST Confirmed" in evidence
    assert "mutable default" in evidence


def test_python_ast_static_analysis_hardcoded_secret(sample_vulnerable_code):
    is_valid, evidence = PythonStaticAnalyzer.verify_code_issue(
        code=sample_vulnerable_code,
        file_path="app.py",
        line_number=4,
        category="security",
        title="Insecure Hardcoded Secret Fallback",
        description="JWT_SECRET falls back to default constant",
    )
    assert is_valid is True
    assert "Hardcoded secret fallback detected" in evidence


def test_python_ast_static_analysis_sql_injection(sample_vulnerable_code):
    is_valid, evidence = PythonStaticAnalyzer.verify_code_issue(
        code=sample_vulnerable_code,
        file_path="app.py",
        line_number=14,
        category="security",
        title="SQL Injection via Formatted String",
        description="Query formatted with f-string without parameters",
    )
    assert is_valid is True
    assert "ast.JoinedStr" in evidence


def test_python_ast_static_analysis_false_positive_disproved(sample_vulnerable_code):
    is_valid, evidence = PythonStaticAnalyzer.verify_code_issue(
        code=sample_vulnerable_code,
        file_path="app.py",
        line_number=10,  # line 10 has no print or zero division or secret
        category="security",
        title="Hardcoded JWT Secret",
        description="jwt secret on line 10",
    )
    assert is_valid is False
    assert "Disproved" in evidence


def test_verification_engine_end_to_end(sample_pr):
    findings = [
        Finding(
            id="f-gt-match",
            benchmark_run_id="run-1",
            reviewer_id="security",
            reviewer_name="Security Reviewer",
            file_path="app.py",
            line_number=4,
            title="Hardcoded JWT Secret Fallback",
            description="Hardcoded secret fallback detected",
            severity=FindingSeverity.CRITICAL,
            category=FindingCategory.SECURITY,
        ),
        Finding(
            id="f-ast-detected",
            benchmark_run_id="run-1",
            reviewer_id="bug-detection",
            reviewer_name="Bug Detection Reviewer",
            file_path="app.py",
            line_number=20,
            title="Unhandled ZeroDivisionError in split_bill",
            description="split_bill divides amount by people without zero check",
            severity=FindingSeverity.HIGH,
            category=FindingCategory.BUG,
        ),
        Finding(
            id="f-false-positive",
            benchmark_run_id="run-1",
            reviewer_id="security",
            reviewer_name="Security Reviewer",
            file_path="app.py",
            line_number=10,
            title="Hardcoded Secret on Empty Line",
            description="Secret exposure claim on line 10",
            severity=FindingSeverity.MEDIUM,
            category=FindingCategory.SECURITY,
        ),
    ]

    verified = VerificationEngine.verify_benchmark_findings(sample_pr, findings)

    # First finding matches ground truth
    assert verified[0].verification_status == VerificationStatus.CONFIRMED
    assert verified[0].verification_method == VerificationMethod.GROUND_TRUTH_MATCH

    # Second finding confirmed via dynamic test execution / AST check
    assert verified[1].verification_status == VerificationStatus.CONFIRMED
    assert verified[1].verification_method in [VerificationMethod.AST_PARSING, VerificationMethod.TEST_EXECUTION]

    # Third finding disproven via AST check
    assert verified[2].verification_status == VerificationStatus.FALSE_POSITIVE
