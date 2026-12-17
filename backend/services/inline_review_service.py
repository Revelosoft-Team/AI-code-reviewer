
class InlineReviewService:
    """Prepare and validate GitHub inline review comments."""

    def build_inline_comments(self, issues, changed_files):
        comments = []

        # Build a map of changed files and their added line numbers
        changed_lines = {}

        for file in changed_files:
            filename = file["filename"]
            patch = file.get("patch", "")

            if not patch:
                continue

            valid_lines = set()
            current_line = None

            for line in patch.splitlines():
                if line.startswith("@@"):
                    import re

                    match = re.search(
                        r"\+(\d+)(?:,(\d+))?",
                        line
                    )

                    if match:
                        current_line = int(match.group(1))

                elif line.startswith("+") and not line.startswith("+++"):
                    if current_line is not None:
                        valid_lines.add(current_line)
                        current_line += 1

                elif line.startswith("-") and not line.startswith("---"):
                    continue

                elif line.startswith(" "):
                    if current_line is not None:
                        current_line += 1

            changed_lines[filename] = valid_lines

        # Validate each AI finding
        for issue in issues:
            filename = issue.get("filename")
            line_number = issue.get("line_number")

            if not filename or not isinstance(line_number, int):
                continue

            if line_number not in changed_lines.get(filename, set()):
                continue

            body = (
                f"**{issue.get('severity', 'medium').upper()} "
                f"— {issue.get('title', 'Code issue')}**\n\n"
                f"{issue.get('description', '')}\n\n"
                f"**Suggested fix:** {issue.get('suggested_fix', 'Review this code.')}"
            )

            comments.append({
                "path": filename,
                "line": line_number,
                "side": "RIGHT",
                "body": body,
            })

        return comments
