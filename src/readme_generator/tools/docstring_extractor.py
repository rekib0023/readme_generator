import ast
from typing import Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class DocstringExtractorInput(BaseModel):
    """Input schema for DocstringExtractor"""

    file_path: str = Field(
        ...,
        description="The path to the Python file to extract docstrings from.",
    )


class DocstringExtractor(BaseTool):
    name: str = "Docstring Extractor"
    description: str = (
        "Extracts docstrings (documentation strings) from a Python file. "
        "Returns module-level docstring, class docstrings, and function docstrings. "
        "Use this to understand what specific files do without reading all the code."
    )
    args_schema: Type[BaseModel] = DocstringExtractorInput

    def _run(self, file_path: str) -> str:
        try:
            with open(file_path, "r", encoding="utf-8") as source:
                tree = ast.parse(source.read())

            extractor = DocstringVisitor()
            extractor.visit(tree)
            return extractor.format_output(file_path)
        except Exception as e:
            return f"Error analyzing file {file_path}: {str(e)}"


class DocstringVisitor(ast.NodeVisitor):
    def __init__(self):
        self.data = {"module": None, "classes": {}, "functions": {}}

    def visit_Module(self, node):
        self.data["module"] = ast.get_docstring(node)
        self.generic_visit(node)

    def visit_ClassDef(self, node):
        self.data["classes"][node.name] = ast.get_docstring(node)
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        self.data["functions"][node.name] = ast.get_docstring(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        """Also capture async function docstrings."""
        self.data["functions"][node.name] = ast.get_docstring(node)
        self.generic_visit(node)

    def format_output(self, file_path: str) -> str:
        """Format extracted docstrings for better readability."""
        output = [f"# Docstrings from {file_path}\n"]

        if self.data["module"]:
            output.append(f"**Module Description:**\n{self.data['module']}\n")
        else:
            output.append("**Module Description:** No module-level docstring found\n")

        if self.data["classes"]:
            output.append(f"\n**Classes ({len(self.data['classes'])}):**")
            for class_name, docstring in self.data["classes"].items():
                if docstring:
                    output.append(f"\n- `{class_name}`: {docstring}")
                else:
                    output.append(f"\n- `{class_name}`: No docstring")

        if self.data["functions"]:
            output.append(f"\n\n**Functions ({len(self.data['functions'])}):**")
            for func_name, docstring in self.data["functions"].items():
                if docstring:
                    # Truncate long docstrings
                    short_doc = (
                        docstring[:100] + "..." if len(docstring) > 100 else docstring
                    )
                    output.append(f"\n- `{func_name}()`: {short_doc}")
                else:
                    output.append(f"\n- `{func_name}()`: No docstring")

        return "\n".join(output)
