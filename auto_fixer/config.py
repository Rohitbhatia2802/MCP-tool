"""
auto_fixer/config.py — All your settings in one place.
Edit these values to match your project.
"""

import os

# ── Log file ──────────────────────────────────────────────────────
# Path to your application log file (relative to project root)
LOG_FILE_PATH = "app.log"

# Keywords to look for in log lines (case-sensitive)
ERROR_KEYWORDS = ["ERROR", "Exception", "Traceback", "CRITICAL"]

# ── Source code ───────────────────────────────────────────────────
# The main source file the AI will try to fix
# Change this to whichever file your errors point to
SOURCE_FILE_TO_FIX = "src/main.py"

# ── Scheduler ─────────────────────────────────────────────────────
# How often to check the log file (in minutes)
CHECK_INTERVAL_MINUTES = 1          # Set to 10 for production use

# Max error lines to send to AI per run (keeps costs low)
MAX_ERRORS_PER_RUN = 5

# ── AI / OpenRouter ───────────────────────────────────────────────
# OpenRouter API base URL
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Model to use via OpenRouter — free options:
#   "mistralai/mistral-7b-instruct"        (fast, free tier)
#   "meta-llama/llama-3.1-8b-instruct"    (good quality, free)
#   "anthropic/claude-3-haiku"             (best quality, paid)
AI_MODEL = "mistralai/mistral-7b-instruct"

# ── Git ───────────────────────────────────────────────────────────
# Prefix for auto-fix branch names
GIT_BRANCH_PREFIX = "autofix"

# Set to True to commit fixes automatically.
# Set to False to only save a report file (safer for beginners).
AUTO_COMMIT = False
