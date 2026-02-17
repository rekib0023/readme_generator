from readme_generator.service.flows.readme_flow import ReadmeFlow
from readme_generator.service.flows.release_notes_flow import ReleaseNotesFlow


class DocumentationService:
    """
    High-level documentation orchestrator.
    """

    def __init__(self, project_path: str):
        self.project_path = project_path

    def run_readme(self):
        flow = ReadmeFlow()
        flow.state.repo_path = self.project_path
        return flow.kickoff()

    def run_release_notes(self):
        flow = ReleaseNotesFlow()
        flow.state.repo_path = self.project_path
        return flow.kickoff()

    def run(self, action: str):
        if action == "readme":
            return self.run_readme()
        elif action == "release":
            return self.run_release_notes()
        else:
            raise ValueError(f"Unsupported action: {action}")
