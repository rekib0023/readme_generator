#!/usr/bin/env python
import argparse
import os
import sys
import warnings

from rich.console import Console
from rich.panel import Panel
from rich.traceback import install

# Install rich traceback handler
install(show_locals=True)

console = Console()

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


# -----------------------------------------------------
# UI Helpers
# -----------------------------------------------------


def print_banner(project_path: str, action: str):
    """Print banner for the tool."""
    project_name = os.path.basename(os.path.abspath(project_path))

    title = (
        "🤖 AI-Powered README Generator"
        if action == "readme"
        else "🚀 AI-Powered Release Notes Generator"
    )

    console.print()
    console.print(
        Panel(
            f"[bold blue]Project:[/bold blue] {project_name}\n"
            f"[bold blue]Path:[/bold blue] {project_path}\n\n"
            f"[italic]Starting {action} generation...[/italic]",
            title=f"[bold green]{title}[/bold green]",
            subtitle="Powered by CrewAI",
            expand=False,
            border_style="green",
        )
    )
    console.print()


def print_success(output_path: str):
    """Print success message."""
    console.print()
    console.print(
        Panel(
            f"""[bold]Documentation generated successfully![/bold]

📍 [bold blue]Location:[/bold blue] {output_path}

You can now:
  • Review the generated file
  • Make manual edits if needed
  • Commit it to your repository""",
            title="[bold green]✅ SUCCESS![/bold green]",
            expand=False,
            border_style="green",
        )
    )
    console.print()


# -----------------------------------------------------
# Validation
# -----------------------------------------------------


def validate_path(path: str) -> str:
    """Validate and normalize the provided path."""
    abs_path = os.path.abspath(path)

    if not os.path.exists(abs_path):
        console.print(f"❌ Error: Path does not exist: {abs_path}", style="bold red")
        sys.exit(1)

    if not os.path.isdir(abs_path):
        console.print(
            f"❌ Error: Path is not a directory: {abs_path}", style="bold red"
        )
        sys.exit(1)

    project_markers = [
        "pyproject.toml",
        "requirements.txt",
        "setup.py",
        "Pipfile",
        "poetry.lock",
        ".git",
    ]

    has_markers = any(
        os.path.exists(os.path.join(abs_path, f)) for f in project_markers
    )

    has_python_files = any(
        f.endswith(".py")
        for f in os.listdir(abs_path)
        if os.path.isfile(os.path.join(abs_path, f))
    )

    if not has_markers and not has_python_files:
        console.print(
            f"⚠️  Warning: No Python project markers or .py files found in {abs_path}",
            style="bold yellow",
        )
        response = console.input("[bold yellow]Continue anyway? (y/N): [/bold yellow]")
        if response.lower() != "y":
            console.print("Aborted.", style="red")
            sys.exit(0)

    return abs_path


# -----------------------------------------------------
# Core Runner
# -----------------------------------------------------


def run(*, action: str, path: str):
    """
    Run documentation generation.

    Args:
        action: readme | release
        path: Absolute path to project
    """
    from readme_generator.service.document_service import DocumentationService

    try:
        print_banner(path, action)

        service = DocumentationService(path)

        status_message = (
            "Generating README..."
            if action == "readme"
            else "Generating Release Notes..."
        )

        with console.status(
            f"[bold green]{status_message}[/bold green]", spinner="dots"
        ):
            service.run(action)

        if action == "readme":
            output_path = os.path.join(path, "README.md")
        else:
            output_path = os.path.join(path, "RELEASE_NOTES.md")

        if os.path.exists(output_path):
            print_success(output_path)
        else:
            console.print(
                f"\n⚠️  Warning: Process completed but {output_path} was not found.",
                style="bold yellow",
            )

    except KeyboardInterrupt:
        console.print(
            "\n\n⚠️  Generation interrupted by user. Exiting...",
            style="bold yellow",
        )
        sys.exit(0)

    except Exception as e:
        console.print(
            "\n❌ Error: An error occurred while generating documentation",
            style="bold red",
        )
        console.print(f"Details: {str(e)}", style="red")

        if os.getenv("DEBUG"):
            console.print_exception(show_locals=True)
        else:
            console.print(
                "\nRun with DEBUG=1 environment variable for full traceback",
                style="dim",
            )

        sys.exit(1)


# -----------------------------------------------------
# CLI Entry Point
# -----------------------------------------------------


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="AI-powered Documentation Generator (README & Release Notes)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate README for current directory
  %(prog)s --type readme

  # Generate Release Notes
  %(prog)s --type release

  # Generate for specific project
  %(prog)s --type release /path/to/project

  # Enable debug mode
  DEBUG=1 %(prog)s --type readme /path/to/project
        """,
    )

    parser.add_argument(
        "--type",
        choices=["readme", "release"],
        default="readme",
        help="Type of documentation to generate (default: readme)",
    )

    parser.add_argument(
        "path",
        nargs="?",
        default=os.getcwd(),
        help="Path to the project directory (default: current directory)",
    )

    parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")

    parser.add_argument(
        "-v", "--verbose", action="store_true", help="Enable verbose output"
    )

    args = parser.parse_args()

    if args.verbose:
        os.environ["DEBUG"] = "1"

    validated_path = validate_path(args.path)

    run(action=args.type, path=validated_path)
