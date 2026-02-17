import re


def clean_markdown_output(content: str) -> str:
    content = content.strip()

    pattern = r"^\s*```(?:markdown|md)?\s*\n(.+)\n```\s*$"
    match = re.match(pattern, content, re.DOTALL)

    if match:
        return match.group(1).rstrip() + "\n"

    return content.rstrip() + "\n"
