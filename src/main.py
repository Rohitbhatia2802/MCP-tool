"""
src/main.py — Sample application with intentional bugs.
These bugs caused the errors you see in app.log.
The auto_fixer will detect those errors and suggest fixes for this file.
"""

import json


# ── Bug 1: IndexError ─────────────────────────────────────────────
# This function crashes when 'index' is out of range.
# Error in log: IndexError: list index out of range

def get_users(index):
    user_list = ["alice", "bob", "charlie"]
    result = user_list[index]   # BUG: no bounds check
    return result


# ── Bug 2: JSONDecodeError ────────────────────────────────────────
# This function crashes when config_str is empty or invalid JSON.
# Error in log: json.JSONDecodeError: Expecting value

def load_config(config_str):
    config = json.loads(config_str)   # BUG: no try/except, crashes on empty string
    return config


# ── App entry point ───────────────────────────────────────────────
if __name__ == "__main__":
    print("App started")
    print(get_users(0))
    print(load_config('{"debug": true}'))
