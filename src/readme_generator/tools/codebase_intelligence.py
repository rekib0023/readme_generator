import ast
from typing import List, Set, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class CodebaseIntelligenceInput(BaseModel):
    """Input schema for CodebaseIntelligence."""

    file_path: str = Field(
        ...,
        description="The path to the Python file to analyze for patterns and architecture.",
    )


class CodebaseIntelligence(BaseTool):
    name: str = "Codebase Intelligence"
    description: str = (
        "Analyzes a Python file to identify architectural patterns, frameworks, "
        "decorators, and design patterns. Detects Flask routes, FastAPI endpoints, "
        "class inheritance patterns, etc. Use this to understand the architectural "
        "approach and tech stack of specific files."
    )
    args_schema: Type[BaseModel] = CodebaseIntelligenceInput

    def _run(self, file_path: str) -> str:
        try:
            with open(file_path, "r", encoding="utf-8") as source:
                tree = ast.parse(source.read())

            visitor = IntelligenceVisitor()
            visitor.visit(tree)
            return visitor.format_summary(file_path)
        except Exception as e:
            return f"Error analyzing intelligence for {file_path}: {str(e)}"


class IntelligenceVisitor(ast.NodeVisitor):
    def __init__(self):
        self.imports: Set[str] = set()
        self.decorators: Set[str] = set()
        self.base_classes: Set[str] = set()
        self.class_count = 0
        self.function_count = 0

    def visit_Import(self, node):
        for alias in node.names:
            self.imports.add(alias.name.split(".")[0])  # Get top-level module
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        if node.module:
            self.imports.add(node.module.split(".")[0])  # Get top-level module
        self.generic_visit(node)

    def visit_ClassDef(self, node):
        self.class_count += 1
        for base in node.bases:
            if isinstance(base, ast.Name):
                self.base_classes.add(base.id)
            elif isinstance(base, ast.Attribute):
                self.base_classes.add(base.attr)

        for decorator in node.decorator_list:
            self.decorators.add(self._get_decorator_name(decorator))
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        self.function_count += 1
        for decorator in node.decorator_list:
            self.decorators.add(self._get_decorator_name(decorator))
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        self.function_count += 1
        for decorator in node.decorator_list:
            self.decorators.add(self._get_decorator_name(decorator))
        self.generic_visit(node)

    def _get_decorator_name(self, node):
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return node.attr
        if isinstance(node, ast.Call):
            return self._get_decorator_name(node.func)
        return "unknown"

    def _detect_frameworks(self) -> List[str]:
        """Detect frameworks based on imports."""
        frameworks = []
        framework_map = {
            "flask": "Flask",
            "fastapi": "FastAPI",
            "django": "Django",
            "sqlalchemy": "SQLAlchemy",
            "pydantic": "Pydantic",
            "pandas": "Pandas",
            "numpy": "NumPy",
            "requests": "Requests",
            "click": "Click CLI",
            "typer": "Typer CLI",
        }

        for imp in self.imports:
            if imp.lower() in framework_map:
                frameworks.append(framework_map[imp.lower()])

        return frameworks

    def _detect_patterns(self) -> List[str]:
        """Detect architectural patterns based on decorators and base classes."""
        patterns = []

        # Web framework patterns
        if any(d in self.decorators for d in ["route", "get", "post", "put", "delete"]):
            patterns.append("REST API endpoints")

        # ORM patterns
        if "Model" in self.base_classes or "Base" in self.base_classes:
            patterns.append("ORM Models")

        # Dependency injection
        if "Depends" in self.decorators:
            patterns.append("Dependency Injection")

        # Data validation
        if "BaseModel" in self.base_classes:
            patterns.append("Data Validation Models (Pydantic)")

        # CLI patterns
        if any(d in self.decorators for d in ["command", "group", "click"]):
            patterns.append("CLI Commands")

        return patterns

    def format_summary(self, file_path: str) -> str:
        """Format analysis results."""
        frameworks = self._detect_frameworks()
        patterns = self._detect_patterns()

        output = [f"# Code Intelligence: {file_path}\n"]

        output.append("**File Statistics:**")
        output.append(f"- Classes: {self.class_count}")
        output.append(f"- Functions: {self.function_count}")

        if frameworks:
            output.append("\n**Frameworks Detected:**")
            for fw in frameworks:
                output.append(f"- {fw}")

        if patterns:
            output.append("\n**Architectural Patterns:**")
            for p in patterns:
                output.append(f"- {p}")

        if self.decorators:
            output.append(
                f"\n**Decorators Used:** {', '.join(sorted(self.decorators))}"
            )

        if self.base_classes:
            output.append(f"\n**Base Classes:** {', '.join(sorted(self.base_classes))}")

        if self.imports:
            # Show top 10 imports
            top_imports = sorted(list(self.imports))[:10]
            output.append(f"\n**Key Imports:** {', '.join(top_imports)}")

        return "\n".join(output)
