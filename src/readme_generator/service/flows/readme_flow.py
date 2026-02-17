import os

from crewai.flow.flow import Flow, listen, start
from pydantic import BaseModel

from readme_generator.crew import ReadmeGenerator
from readme_generator.tools.project_scanner import ProjectScanner
from readme_generator.utils.markdown import clean_markdown_output


class ReadmeState(BaseModel):
    repo_path: str = ""
    project_summary: str = ""
    existing_readme: str = ""
    final_readme: str = ""


class ReadmeFlow(Flow[ReadmeState]):
    @start()
    def analyze_code(self):
        """Step 1: Scan the project structure and gather context."""
        print(f"🔍 Scanning project at: {self.state.repo_path}")

        scanner = ProjectScanner()
        scan_result = scanner._run(file_path=self.state.repo_path)

        self.state.project_summary = scan_result
        print("✅ Project scan complete")

        readme_path = os.path.join(self.state.repo_path, "README.md")
        if os.path.exists(readme_path):
            try:
                with open(readme_path, "r", encoding="utf-8") as f:
                    self.state.existing_readme = f.read()
                print("📄 Found existing README")
            except Exception as e:
                print(f"⚠️  Error reading README: {e}")
                self.state.existing_readme = ""
        else:
            self.state.existing_readme = ""

    @listen(analyze_code)
    def generate_readme(self):
        """Step 2: Generate README using CrewAI agents."""
        print("\n🤖 Starting AI-powered README generation...\n")

        inputs = {
            "repo_path": self.state.repo_path,
            "project_summary": self.state.project_summary,
            "existing_readme": self.state.existing_readme,
        }

        generator = ReadmeGenerator()
        generator.project_path = self.state.repo_path

        result = generator.crew().kickoff(inputs=inputs)

        # Store raw output
        raw_output = str(result.raw) if hasattr(result, "raw") else str(result)
        self.state.final_readme = raw_output

        print("\n✅ README generation complete!")
        return result

    @listen(generate_readme)
    def save_readme(self, result):
        """Step 3: Clean and save to file."""
        output_path = os.path.join(self.state.repo_path, "README.md")

        try:
            cleaned_content = clean_markdown_output(self.state.final_readme)

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(cleaned_content)

            print(f"\n✅ README saved to: {output_path}")
            return output_path

        except Exception as e:
            print(f"\n❌ Error saving: {e}")
            raise
