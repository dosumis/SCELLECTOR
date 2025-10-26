import sys
import os

def generate_deepsearch_prompt(project_folder: str) -> str:
    """
    Loads the contents of Projects/General_prompt.md and the prompt.md file under the specified project folder.
    Returns a formatted string with both contents.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    projects_dir = os.path.join(base_dir, "Projects")
    general_prompt_path = os.path.join(projects_dir, "General_prompt.md")
    project_prompt_path = os.path.join(projects_dir, project_folder, "prompt.md")

    try:
        with open(general_prompt_path, "r", encoding="utf-8") as f:
            general_prompt = f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"General prompt file not found at {general_prompt_path}")

    try:
        with open(project_prompt_path, "r", encoding="utf-8") as f:
            project_prompt = f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Project prompt file not found at {project_prompt_path}")

    return general_prompt.format(project_specific_annotation_description=project_prompt)

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate DeepSearch prompt for a project.")
    parser.add_argument("project_folder", help="Name of the folder under Projects")
    args = parser.parse_args()

    try:
        result = generate_deepsearch_prompt(args.project_folder)
        print(result)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)