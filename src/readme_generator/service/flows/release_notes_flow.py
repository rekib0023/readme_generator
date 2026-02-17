import os

from crewai.flow.flow import Flow, listen, start
from pydantic import BaseModel

from readme_generator.crew import ReleaseNotesGenerator
from readme_generator.tools.github import GitHubIntegration
from readme_generator.utils.markdown import clean_markdown_output


class ReleaseNotesState(BaseModel):
    repo_path: str = ""
    compare_branch: str = "prod"
    base_branch: str = "stage"
    git_changes: str = ""
    sample_release_note: str = ""
    final_release_note: str = ""


class ReleaseNotesFlow(Flow[ReleaseNotesState]):
    @start()
    def collect_git_changes(self):
        print("🔍 Collecting stage → prod changes...")

        git = GitHubIntegration()

        self.state.git_changes = git.get_release_changes(
            repo_path=self.state.repo_path,
            base=self.state.base_branch,
            compare=self.state.compare_branch,
        )

        template_path = os.path.join(
            os.path.dirname(__file__), "sample_release_note.md"
        )

        if not os.path.exists(template_path):
            raise FileNotFoundError("sample_release_note.md not found")

        with open(template_path, "r", encoding="utf-8") as f:
            self.state.sample_release_note = f.read()

        print("✅ Git changes collected")

    @listen(collect_git_changes)
    def generate_release_notes(self):
        print("\n🤖 Generating Release Notes...\n")

        inputs = {
            "git_diff_summary": self.state.git_changes,
            "sample_release_note": self.state.sample_release_note,
        }

        generator = ReleaseNotesGenerator()
        result = generator.crew().kickoff(inputs=inputs)

        self.state.final_release_note = (
            str(result.raw) if hasattr(result, "raw") else str(result)
        )

        print("✅ Release notes generation complete!")
        return result

    @listen(generate_release_notes)
    def save_release_notes(self, result):
        output_path = os.path.join(self.state.repo_path, "RELEASE_NOTES.md")

        cleaned = clean_markdown_output(self.state.final_release_note)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(cleaned)

        print(f"✅ Release Notes saved to: {output_path}")
        return output_path
