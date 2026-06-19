"""
auto_fixer/git_helper.py — Creates a new Git branch and commits the AI's fix.

What it does step by step:
  1. Opens your Git repository
  2. Creates a new branch called autofix/YYYYMMDD-HHMMSS
  3. Writes the fixed code to the source file
  4. Stages (git add) and commits the file
  5. Returns you to the original branch

After running, you review the fix with:
  git diff main autofix/<timestamp>
Then merge if it looks good:
  git checkout main && git merge autofix/<timestamp>
"""

import os
import sys
import datetime

sys.path.insert(0, os.path.dirname(__file__))
from config import GIT_BRANCH_PREFIX, AUTO_COMMIT


def commit_fix(fixed_code: str, file_to_fix: str, summary: str) -> dict:
    """
    Writes fixed_code to file_to_fix, creates a new branch, and commits.

    Parameters:
      fixed_code  — the corrected Python code from the AI
      file_to_fix — path to the file to overwrite (e.g. "src/main.py")
      summary     — short description for the commit message

    Returns a dict with:
      { "success": bool, "branch": str, "message": str }
    """
    try:
        # Import git here so the whole tool doesn't crash if gitpython isn't installed
        from git import Repo, InvalidGitRepositoryError
    except ImportError:
        return {
            "success": False,
            "branch": "",
            "message": "gitpython not installed. Run: pip install gitpython",
        }

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    try:
        repo = Repo(project_root)
    except Exception:
        return {
            "success": False,
            "branch": "",
            "message": (
                "This folder is not a Git repository.\n"
                f"Run this in your project root:\n  cd {project_root}\n  git init\n  git add .\n  git commit -m 'initial commit'"
            ),
        }

    # Remember where we started so we can go back
    original_branch = repo.active_branch.name

    timestamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    branch_name = f"{GIT_BRANCH_PREFIX}/{timestamp}"

    try:
        # Create and switch to the new branch
        new_branch = repo.create_head(branch_name)
        new_branch.checkout()
        print(f"  🌿 Created branch: {branch_name}")

        # Write the fixed code
        full_path = os.path.join(project_root, file_to_fix)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        with open(full_path, "w", encoding="utf-8") as f:
            f.write(fixed_code)
        print(f"  ✏️  Wrote fix to: {file_to_fix}")

        # Stage the file
        repo.index.add([file_to_fix])

        # Build commit message
        commit_message = (
            f"autofix: {summary}\n\n"
            f"This fix was generated automatically by auto_error_fixer.\n"
            f"Branch: {branch_name}\n"
            f"⚠️  Review before merging to {original_branch}."
        )

        repo.index.commit(commit_message)
        print(f"  ✅ Fix committed to branch: {branch_name}")

        # Go back to original branch
        repo.heads[original_branch].checkout()
        print(f"  ↩️  Returned to branch: {original_branch}")

        return {
            "success": True,
            "branch": branch_name,
            "message": f"Fix committed to {branch_name}",
        }

    except Exception as e:
        # Try to get back to original branch on failure
        try:
            repo.heads[original_branch].checkout()
        except Exception:
            pass
        return {
            "success": False,
            "branch": "",
            "message": f"Git operation failed: {e}",
        }


def save_fix_report(ai_response: str, error_text: str, fixed_code: str | None) -> str:
    """
    Saves the AI's fix as a plain text report file instead of committing.
    Use this when AUTO_COMMIT = False in config.py.

    Returns the path of the saved report.
    """
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    timestamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    report_path = os.path.join(project_root, f"fix_report_{timestamp}.txt")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("=" * 60 + "\n")
        f.write("AUTO ERROR FIXER — FIX REPORT\n")
        f.write(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")

        f.write("ERRORS DETECTED IN LOG:\n")
        f.write("-" * 40 + "\n")
        f.write(error_text + "\n\n")

        f.write("AI EXPLANATION & FULL RESPONSE:\n")
        f.write("-" * 40 + "\n")
        f.write(ai_response + "\n\n")

        if fixed_code:
            f.write("EXTRACTED FIXED CODE:\n")
            f.write("-" * 40 + "\n")
            f.write(fixed_code + "\n")

    print(f"  📄 Fix report saved: fix_report_{timestamp}.txt")
    return report_path
