# ReadmeGenerator Crew

Welcome to the ReadmeGenerator Crew project, powered by [crewAI](https://crewai.com). This project is a Python library with CLI capabilities designed to streamline the setup of a multi-agent AI system, enabling effective collaboration between AI agents on complex tasks. Our goal is to harness collective intelligence and capabilities to generate comprehensive documentation.

## Description

The ReadmeGenerator Crew simplifies the configuration and execution of multi-agent systems using the crewAI framework. It allows users to easily define roles and tasks for AI agents via configuration files, facilitating efficient teamwork and task management for complex objectives. This project is especially useful for generating documentation and managing document generation workflows.

## Features

- Simplified setup of AI agent collaboration via configuration files.
- Command Line Interface (CLI) for executing and managing AI agents and tasks.
- Customizable agent and task definitions with YAML files.
- Supports dynamic and styled console output using the `rich` library.
- Utilizes `crewAI` for efficient multi-agent system management.

## Tech Stack

- **Programming Language**: Python (>=3.10 <3.14)
- **Frameworks and Libraries**: `crewAI`, `rich`
- **Dependency Management**: UV for managing dependencies

## Installation

Ensure you have Python >=3.10 and <3.14 installed on your system.

1. **Install UV for Dependency Management**:
    ```bash
    pip install uv
    ```

2. **Navigate to Your Project Directory and Install Dependencies**:
   
   Optionally, you can lock the dependencies and install them with the following CLI command:
    ```bash
    crewai install
    ```

## Usage

To run the project and initiate your AI agent crew, navigate to the root of the project directory and execute:

```bash
$ crewai run
```

This command starts the ReadMe generator crew, configuring agents and assigning them tasks as specified in your configuration files. The default setup will generate a `report.md` file in the root directory as an example.

## Project Structure

- **`src/readme_generator/main.py`**: Main entry point for CLI interactions and functions for running documentation generation.
- **`src/readme_generator/crew.py`**: Used for customizing logic, tools, and task-specific arguments.
- **`config/`**: Contains YAML configuration files (`agents.yaml` and `tasks.yaml`) that define agent roles and task configurations.
- **`service/document_service.py`, `flows/`**: Manage document generation processes and agent interactions.

## Contributing

Contributions are welcome! Please submit issues or pull requests on [GitHub](https://github.com/joaomdmoura/crewai) for any bugs or feature requests.

## License

This project is licensed under the MIT License.

For further support, visit our [documentation](https://docs.crewai.com), join our [Discord](https://discord.com/invite/X4JWnZnxPb), or reach out via our [GitHub repository](https://github.com/joaomdmoura/crewai).

Let's create wonders together with the power and simplicity of crewAI.
