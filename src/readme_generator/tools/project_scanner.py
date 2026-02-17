import os
from typing import Dict, List, Type

import tomllib
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class ProjectScannerInput(BaseModel):
    """Input schema for ProjectScanner"""

    file_path: str = Field(
        default=".",
        description="The root directory path of the project to scan. Defaults to current directory.",
    )


class ProjectScanner(BaseTool):
    name: str = "Project Scanner"
    description: str = (
        "Scans a Python project to provide a high-level overview. "
        "Returns a file tree, list of dependencies, and identifies potential entry points. "
        "Use this tool first to understand the project structure before diving into specific files."
    )
    args_schema: Type[BaseModel] = ProjectScannerInput

    def _run(self, file_path: str = ".") -> str:
        try:
            scanner = ScannerInternal(file_path)
            return scanner.scan()
        except Exception as e:
            return f"Error scanning project at {file_path}: {str(e)}"  # Fixed: was raise, should be return


class ScannerInternal:
    def __init__(self, path: str):
        self.path = os.path.abspath(path)
        self.ignore_patterns = [
            "__pycache__",
            ".git",
            ".venv",
            "venv",
            "env",
            ".env",
            ".idea",
            ".vscode",
            ".pytest_cache",
            ".ruff_cache",
            "node_modules",
            ".DS_Store",
            "dist",
            "build",
            "*.egg-info",
        ]

    def scan(self) -> str:
        tree = self._generate_tree()
        deps = self._get_dependencies()
        entry_points = self._find_entry_points(tree["python_files"])
        project_type = self._detect_project_type(deps, tree["python_files"])

        # Format output for better readability
        output = f"""
            # Project Scan Results

            **Project Root:** {self.path}

            **Project Type:** {project_type}

            **Entry Points:**
            {self._format_list(entry_points) if entry_points else "- No standard entry points found"}

            **Dependencies ({len(deps)} total):**
            {self._format_list(deps) if deps else "- No dependencies found"}

            **Python Files ({len(tree["python_files"])} total):**
            {self._format_list(tree["python_files"][:10])}  # Show first 10
            {"... and more" if len(tree["python_files"]) > 10 else ""}

            **File Tree:**
            ```
            {tree["structure"]}
            ```
            """
        return output.strip()

    def _format_list(self, items: List[str]) -> str:
        """Format a list as markdown bullet points."""
        return "\n".join(f"- {item}" for item in items)

    def _should_ignore(self, name: str) -> bool:
        return name in self.ignore_patterns or any(
            name.endswith(p.replace("*", "")) for p in self.ignore_patterns if "*" in p
        )

    def _generate_tree(self) -> Dict:
        tree_lines = []
        python_files = []

        for root, dirs, files in os.walk(self.path):
            dirs[:] = [d for d in dirs if not self._should_ignore(d)]

            level = root.replace(self.path, "").count(os.sep)
            indent = " " * 4 * level
            tree_lines.append(f"{indent}{os.path.basename(root)}/\n")

            subindent = " " * 4 * (level + 1)
            for f in files:
                if self._should_ignore(f):
                    continue
                tree_lines.append(f"{subindent}{f}\n")
                if f.endswith(".py"):
                    python_files.append(
                        os.path.relpath(os.path.join(root, f), self.path)
                    )

        return {
            "structure": "".join(tree_lines),
            "python_files": python_files,
        }

    def _get_dependencies(self) -> List[str]:
        deps = []

        # pyproject.toml
        toml_path = os.path.join(self.path, "pyproject.toml")
        if os.path.exists(toml_path):
            try:
                with open(toml_path, "rb") as f:
                    data = tomllib.load(f)
                # Standard
                if "project" in data and "dependencies" in data["project"]:
                    deps.extend(data["project"]["dependencies"])
                # Poetry
                if (
                    "tool" in data
                    and "poetry" in data.get("tool", {})
                    and "dependencies" in data["tool"]["poetry"]
                ):
                    deps.extend(
                        [
                            k
                            for k in data["tool"]["poetry"]["dependencies"]
                            if k != "python"
                        ]
                    )
            except Exception:
                pass

        # requirements.txt
        req_path = os.path.join(self.path, "requirements.txt")
        if os.path.exists(req_path):
            try:
                with open(req_path, "r") as f:
                    deps.extend(
                        [
                            line.strip()
                            for line in f
                            if line.strip() and not line.startswith("#")
                        ]
                    )
            except Exception:
                pass

        return list(set(deps))

    def _find_entry_points(self, files: List[str]) -> List[str]:
        """Find likely entry point files."""
        candidates = [
            "main.py",
            "app.py",
            "run.py",
            "manage.py",
            "cli.py",
            "__main__.py",
        ]
        return [f for f in files if os.path.basename(f) in candidates]

    def _detect_project_type(self, deps: List[str], files: List[str]) -> str:
        """Detect the type of Python project."""
        deps_lower = [d.lower() for d in deps]

        # Web frameworks
        if any("flask" in d for d in deps_lower):
            return "Flask Web Application"
        if any("fastapi" in d for d in deps_lower):
            return "FastAPI Web Application"
        if any("django" in d for d in deps_lower):
            return "Django Web Application"

        # Data science
        if any(
            d in deps_lower
            for d in ["pandas", "numpy", "scikit-learn", "tensorflow", "pytorch"]
        ):
            return "Data Science / ML Project"

        # CLI tools
        if any(d in deps_lower for d in ["click", "typer", "argparse"]):
            return "CLI Application"

        # Automation/Scraping
        if any(d in deps_lower for d in ["selenium", "beautifulsoup4", "scrapy"]):
            return "Web Scraping / Automation"

        # Check for setup.py or pyproject.toml with package config
        if "setup.py" in files or os.path.exists(
            os.path.join(self.path, "pyproject.toml")
        ):
            return "Python Package/Library"

        return "General Python Project"
