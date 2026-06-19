"""
auto_fixer/watcher.py — Reads the log file and finds error blocks.

How it works:
  - Opens the log file and reads only NEW lines since last check
  - Groups related lines together (e.g. a full Traceback block)
  - Returns a list of error groups ready to send to the AI
"""

import os
import sys

# Allow running from any directory
sys.path.insert(0, os.path.dirname(__file__))
from config import LOG_FILE_PATH, ERROR_KEYWORDS, MAX_ERRORS_PER_RUN

# We track how far into the file we've already read,
# so we never re-process the same errors twice.
_last_byte_position = 0


def get_new_errors() -> list[str]:
    """
    Reads the log file from where we last stopped.
    Returns a list of error strings (one per error event).

    Example return value:
      [
        "ERROR File src/main.py line 42 ... IndexError: list index out of range",
        "ERROR File src/utils.py line 17 ... ZeroDivisionError: division by zero",
      ]
    """
    global _last_byte_position

    # Resolve path relative to the project root (one level up from this file)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    log_path = os.path.join(project_root, LOG_FILE_PATH)

    if not os.path.exists(log_path):
        print(f"  ⚠️  Log file not found: {log_path}")
        print(f"      Make sure LOG_FILE_PATH in config.py is correct.")
        return []

    error_groups = []       # Final list of error strings to return
    current_group = []      # Lines belonging to the current error block
    inside_error = False    # Are we currently inside an error block?

    with open(log_path, "r", encoding="utf-8", errors="replace") as f:
        # Jump to where we left off last time
        f.seek(_last_byte_position)

        for line in f:
            stripped = line.strip()

            # Check if this line contains an error keyword
            is_error_line = any(kw in stripped for kw in ERROR_KEYWORDS)

            if is_error_line:
                inside_error = True
                current_group.append(stripped)

            elif inside_error:
                # We've moved past the error block — save it
                if current_group:
                    error_groups.append("\n".join(current_group))
                    current_group = []
                inside_error = False

        # Save any open block at end of file
        if current_group:
            error_groups.append("\n".join(current_group))

        # Remember where we finished so next run picks up here
        _last_byte_position = f.tell()

    if not error_groups:
        return []

    # Only return up to the configured limit
    return error_groups[:MAX_ERRORS_PER_RUN]


def reset_position():
    """
    Reset the read position to re-process the log from the beginning.
    Useful for testing.
    """
    global _last_byte_position
    _last_byte_position = 0
    print("  🔄 Log file position reset — will re-read from beginning.")
