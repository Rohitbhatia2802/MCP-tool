"""
auto_fixer/scheduler.py — The main entry point. Run this file to start the tool.

Usage:
  python auto_fixer/scheduler.py

What happens:
  1. Runs a check immediately on startup
  2. Then checks again every CHECK_INTERVAL_MINUTES (set in config.py)
  3. On each check:
       a. Reads new errors from app.log
       b. Sends errors to AI via OpenRouter
       c. Commits the fix to a new Git branch (or saves a report)
  4. Keeps running until you press Ctrl+C
"""

import os
import sys
import time
import datetime

# Make sure Python can find our sibling modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from watcher import get_new_errors
from ai_fixer import ask_ai_to_fix, extract_fixed_code, extract_summary
from git_helper import commit_fix, save_fix_report
from config import (
    CHECK_INTERVAL_MINUTES,
    SOURCE_FILE_TO_FIX,
    AUTO_COMMIT,
)

# ── Install 'schedule' if missing ────────────────────────────────
try:
    import schedule
except ImportError:
    print("Installing 'schedule' library...")
    os.system(f"{sys.executable} -m pip install schedule -q")
    import schedule


def _banner(text: str):
    print("\n" + "─" * 55)
    print(f"  {text}")
    print("─" * 55)


def run_check():
    """
    Core job:  read logs → ask AI → commit fix (or save report).
    This is called once immediately, then on every scheduled interval.
    """
    now = datetime.datetime.now().strftime("%H:%M:%S")
    _banner(f"🔍  Log check at {now}")

    # ── Step 1: Read new errors ──────────────────────────────────
    errors = get_new_errors()

    if not errors:
        print("  ✅ No new errors found. Everything looks good!\n")
        return

    print(f"  ⚠️  Found {len(errors)} error group(s):\n")
    for i, err in enumerate(errors, 1):
        # Print just the first line of each error for brevity
        first_line = err.splitlines()[0] if err else ""
        print(f"  [{i}] {first_line}")
    print()

    # Combine all errors into one block for the AI
    combined_errors = "\n\n--- Error Group ---\n".join(errors)

    # ── Step 2: Load source code (so AI gives a targeted fix) ────
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    source_path = os.path.join(project_root, SOURCE_FILE_TO_FIX)
    source_code = ""

    if os.path.exists(source_path):
        with open(source_path, "r", encoding="utf-8") as f:
            source_code = f.read()
        print(f"  📂 Loaded source: {SOURCE_FILE_TO_FIX}")
    else:
        print(f"  ℹ️  Source file not found ({SOURCE_FILE_TO_FIX}) — AI will work from error text only.")

    # ── Step 3: Ask the AI ───────────────────────────────────────
    try:
        ai_response = ask_ai_to_fix(combined_errors, source_code)
    except ValueError as e:
        print(f"\n{e}\n")
        return
    except Exception as e:
        print(f"  ❌ Unexpected AI error: {e}\n")
        return

    # Pull the fixed code and summary out of the response
    fixed_code = extract_fixed_code(ai_response)
    summary = extract_summary(ai_response)

    print(f"\n  💬 AI Summary: {summary}\n")

    # ── Step 4: Commit or save report ────────────────────────────
    if AUTO_COMMIT and fixed_code:
        result = commit_fix(
            fixed_code=fixed_code,
            file_to_fix=SOURCE_FILE_TO_FIX,
            summary=summary,
        )
        if result["success"]:
            print(f"\n  🎉 Done! Review with:")
            print(f"     git diff main {result['branch']}")
            print(f"  To merge:  git checkout main && git merge {result['branch']}")
        else:
            print(f"\n  ⚠️  Commit failed: {result['message']}")
            print("  Falling back to report file...")
            save_fix_report(ai_response, combined_errors, fixed_code)

    else:
        # Save as a report file (safe mode — doesn't touch your code)
        if not fixed_code:
            print("  ℹ️  No code block found in AI response — saving full response as report.")
        save_fix_report(ai_response, combined_errors, fixed_code)

    print()


# ── Entry point ──────────────────────────────────────────────────
if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════╗
║          🤖  AUTO ERROR FIXER  🤖                   ║
║                                                      ║
║  Watches your logs · Fixes bugs with AI              ║
║  Commits fixes to a new Git branch automatically     ║
╚══════════════════════════════════════════════════════╝
""")
    print(f"  📋 Config:")
    print(f"     Log file     : {os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'app.log'))}")
    print(f"     Source file  : {SOURCE_FILE_TO_FIX}")
    print(f"     Check every  : {CHECK_INTERVAL_MINUTES} minute(s)")
    print(f"     Auto commit  : {'Yes' if AUTO_COMMIT else 'No (report mode)'}")
    print(f"     Press Ctrl+C to stop.\n")

    # Run once immediately
    run_check()

    # Schedule recurring runs
    schedule.every(CHECK_INTERVAL_MINUTES).minutes.do(run_check)

    print(f"  ⏰ Next check in {CHECK_INTERVAL_MINUTES} minute(s)...\n")

    # Keep alive — check every 10 seconds if a job is due
    try:
        while True:
            schedule.run_pending()
            time.sleep(10)
    except KeyboardInterrupt:
        print("\n\n  👋 Auto Error Fixer stopped. Bye!\n")
