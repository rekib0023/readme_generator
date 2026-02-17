# crew.py
from typing import Optional

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from readme_generator.tools.codebase_intelligence import CodebaseIntelligence
from readme_generator.tools.docstring_extractor import DocstringExtractor
from readme_generator.tools.project_scanner import ProjectScanner


@CrewBase
class ReadmeGenerator:
    """ReadmeGenerator crew"""

    agents_config = "config/readme/agents.yaml"
    tasks_config = "config/readme/tasks.yaml"

    # Add this to store project path
    project_path: Optional[str] = None

    @agent
    def code_analyzer(self) -> Agent:
        """Senior Software Architect who analyzes codebases."""

        return Agent(
            config=self.agents_config["code_analyzer"],
            tools=[
                ProjectScanner(),
                CodebaseIntelligence(),
                DocstringExtractor(),
            ],
        )

    @agent
    def readme_writer(self) -> Agent:
        """Technical Documentation Writer."""
        return Agent(
            config=self.agents_config["readme_writer"],
            tools=[],
        )

    @agent
    def readme_reviewer(self) -> Agent:
        """Documentation Quality Reviewer."""

        return Agent(
            config=self.agents_config["readme_reviewer"],
            tools=[],
        )

    @task
    def analyze_codebase(self) -> Task:
        """First task: Deep code analysis."""
        return Task(
            config=self.tasks_config["analyze_codebase"],
        )

    @task
    def generate_readme(self) -> Task:
        """Second task: Write README based on analysis."""
        return Task(
            config=self.tasks_config["generate_readme"],
        )

    @task
    def review_readme(self) -> Task:
        """Third task: Review and polish README."""
        return Task(
            config=self.tasks_config["review_readme"],
        )

    @crew
    def crew(self) -> Crew:
        """Creates the ReadmeGenerator crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )


@CrewBase
class ReleaseNotesGenerator:
    """ReleaseNotesGenerator crew"""

    agents_config = "config/release/agents.yaml"
    tasks_config = "config/release/tasks.yaml"

    @agent
    def release_notes_writer(self) -> Agent:
        """Release Note Writer"""

        return Agent(
            config=self.agents_config["release_notes_writer"],
            tools=[],
        )

    @agent
    def release_notes_reviewer(self) -> Agent:
        """Release Note Reviewer"""

        return Agent(
            config=self.agents_config["release_notes_reviewer"],
            tools=[],
        )

    @task
    def generate_release_notes(self) -> Task:
        """Generate Release notes for the current code changes."""
        return Task(
            config=self.tasks_config["generate_release_notes"],
        )

    @task
    def review_release_notes(self) -> Task:
        """Review and polish the generated release notes."""
        return Task(
            config=self.tasks_config["review_release_notes"],
        )

    @crew
    def crew(self) -> Crew:
        """Creates the ReleaseNotesGenerator crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
