import re
from typing import List, Dict, Any, Optional
from app.models.schemas import ChangedFile


class DiffParser:
    """
    Parses unified git diffs into structured file changes and maps line numbers.
    """

    @staticmethod
    def parse_unified_diff(diff_text: str) -> List[ChangedFile]:
        if not diff_text or not diff_text.strip():
            return []

        files: List[ChangedFile] = []
        raw_files = re.split(r"(?=diff --git )", diff_text)

        for chunk in raw_files:
            chunk = chunk.strip()
            if not chunk:
                continue

            header_match = re.search(r"diff --git a/(.+?) b/(.+)", chunk)
            if not header_match:
                continue

            old_path = header_match.group(1)
            new_path = header_match.group(2)
            filename = new_path if new_path != "/dev/null" else old_path

            status = "modified"
            if "new file mode" in chunk or old_path == "/dev/null":
                status = "added"
            elif "deleted file mode" in chunk or new_path == "/dev/null":
                status = "deleted"

            additions = len(re.findall(r"^\+[^\+]", chunk, re.MULTILINE))
            deletions = len(re.findall(r"^-[^-]", chunk, re.MULTILINE))

            # Extract new content if this is a newly created file chunk
            new_content = DiffParser._reconstruct_new_content(chunk)

            files.append(
                ChangedFile(
                    filename=filename,
                    status=status,
                    additions=additions,
                    deletions=deletions,
                    patch=chunk,
                    new_content=new_content,
                )
            )

        return files

    @staticmethod
    def _reconstruct_new_content(patch: str) -> Optional[str]:
        """
        Reconstructs new file content from the diff patch for inspection/verification.
        """
        lines = []
        in_hunk = False
        for line in patch.splitlines():
            if line.startswith("@@"):
                in_hunk = True
                continue
            if not in_hunk:
                continue
            if line.startswith("+") and not line.startswith("+++"):
                lines.append(line[1:])
            elif line.startswith(" ") and not line.startswith("---"):
                lines.append(line[1:])
        return "\n".join(lines) if lines else None

    @staticmethod
    def extract_line_context(content: str, line_number: int, context_lines: int = 3) -> Dict[str, Any]:
        """
        Extracts code snippet around a specific line number.
        """
        if not content:
            return {"snippet": "", "line_number": line_number, "start_line": 1}

        lines = content.splitlines()
        total_lines = len(lines)
        if line_number < 1 or line_number > total_lines:
            return {"snippet": "", "line_number": line_number, "start_line": 1}

        start_idx = max(0, line_number - 1 - context_lines)
        end_idx = min(total_lines, line_number + context_lines)

        snippet_lines = []
        for i in range(start_idx, end_idx):
            curr_line = i + 1
            prefix = " > " if curr_line == line_number else "   "
            snippet_lines.append(f"{prefix}{curr_line:3d} | {lines[i]}")

        return {
            "snippet": "\n".join(snippet_lines),
            "line_number": line_number,
            "start_line": start_idx + 1,
            "end_line": end_idx,
        }
