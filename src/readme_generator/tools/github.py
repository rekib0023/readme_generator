import subprocess


class GitHubIntegration:
    def clone_repo(self, github_url: str, target_dir: str) -> str:
        """Clone a GitHub repository."""
        try:
            subprocess.run(
                ["git", "clone", github_url, target_dir],
                check=True,
                capture_output=True,
            )
            return target_dir
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to clone repo: {e.stderr.decode()}")

    def commit_and_push(self, repo_path: str, message: str = "docs: Update README.md"):
        """Commit and push README changes."""
        subprocess.run(["git", "add", "README.md"], cwd=repo_path, check=True)
        subprocess.run(["git", "commit", "-m", message], cwd=repo_path, check=True)
        subprocess.run(["git", "push"], cwd=repo_path, check=True)

    def create_pull_request(self, repo_path: str, title: str, body: str):
        """Create PR using GitHub CLI."""
        subprocess.run(
            ["gh", "pr", "create", "--title", title, "--body", body],
            cwd=repo_path,
            check=True,
        )

    def get_diff(self, repo_path: str, base: str, compare: str) -> str:
        """
        Get commit differences between two branches.
        Example:
            get_diff("/repo", "main", "feature-branch")

        Returns:
            Commit log summary between branches.
        """

        try:
            # Ensure latest remote state
            subprocess.run(
                ["git", "fetch", "--all"],
                cwd=repo_path,
                check=True,
                capture_output=True,
                text=True,
            )

            # Get commit log between branches
            result = subprocess.run(
                ["git", "log", f"{base}..{compare}", "--oneline"],
                cwd=repo_path,
                check=True,
                capture_output=True,
                text=True,
            )

            return result.stdout.strip()

        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to get diff: {e.stderr}")

    def get_diff_files(self, repo_path: str, base: str, compare: str) -> str:
        """
        Get file-level changes between two branches.
        """

        try:
            subprocess.run(
                ["git", "fetch", "--all"],
                cwd=repo_path,
                check=True,
                capture_output=True,
                text=True,
            )

            result = subprocess.run(
                ["git", "diff", "--name-status", f"{base}..{compare}"],
                cwd=repo_path,
                check=True,
                capture_output=True,
                text=True,
            )

            return result.stdout.strip()

        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to get diff files: {e.stderr}")

    def get_release_changes(
        self,
        repo_path: str,
        base: str = "prod",
        compare: str = "stage",
    ) -> str:
        """
        Get commits that exist in stage but not in prod.
        Used for generating release notes when promoting stage → prod.
        """

        try:
            # Fetch latest remote branches
            subprocess.run(
                ["git", "fetch", "origin"],
                cwd=repo_path,
                check=True,
                capture_output=True,
                text=True,
            )

            # Get structured commit logs
            result = subprocess.run(
                [
                    "git",
                    "log",
                    f"origin/{base}..origin/{compare}",
                    "--pretty=format:%h|%an|%s",
                ],
                cwd=repo_path,
                check=True,
                capture_output=True,
                text=True,
            )

            return result.stdout.strip()

        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to get release changes: {e.stderr}")
