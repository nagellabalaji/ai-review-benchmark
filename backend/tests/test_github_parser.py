import pytest
from app.services.github_service import GitHubService
from app.utils.diff_parser import DiffParser


def test_parse_pr_identifier_full_url():
    url = "https://github.com/proofline/ai-benchmark/pull/42"
    owner, repo, pr_number = GitHubService.parse_pr_identifier(url)
    assert owner == "proofline"
    assert repo == "ai-benchmark"
    assert pr_number == 42


def test_parse_pr_identifier_repo_and_number():
    url = "https://github.com/facebook/react"
    owner, repo, pr_number = GitHubService.parse_pr_identifier(url, pr_number=1234)
    assert owner == "facebook"
    assert repo == "react"
    assert pr_number == 1234


def test_parse_pr_identifier_shorthand():
    url = "torvalds/linux"
    owner, repo, pr_number = GitHubService.parse_pr_identifier(url, pr_number=99)
    assert owner == "torvalds"
    assert repo == "linux"
    assert pr_number == 99


def test_parse_pr_identifier_invalid():
    with pytest.raises(ValueError):
        GitHubService.parse_pr_identifier("invalid-url-without-pr-number")


def test_diff_parser_unified():
    diff_sample = """diff --git a/src/index.js b/src/index.js
new file mode 100644
index 0000000..abcdef1
--- /dev/null
+++ b/src/index.js
@@ -0,0 +1,5 @@
+const express = require('express');
+const app = express();
+app.get('/', (req, res) => res.send('OK'));
+app.listen(3000);
"""
    files = DiffParser.parse_unified_diff(diff_sample)
    assert len(files) == 1
    assert files[0].filename == "src/index.js"
    assert files[0].status == "added"
    assert files[0].additions == 4
    assert files[0].deletions == 0
    assert "express" in files[0].new_content


def test_diff_parser_extract_context():
    content = "line 1\nline 2\nline 3\nline 4\nline 5\nline 6\nline 7"
    ctx = DiffParser.extract_line_context(content, line_number=4, context_lines=2)
    assert ctx["line_number"] == 4
    assert ctx["start_line"] == 2
    assert ctx["end_line"] == 6
    assert ">   4 | line 4" in ctx["snippet"]
