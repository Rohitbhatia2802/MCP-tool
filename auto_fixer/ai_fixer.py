"""
auto_fixer/ai_fixer.py — Sends errors to an AI model via OpenRouter and gets fix suggestions.

OpenRouter is a single API that lets you access many AI models
(Claude, GPT-4, Mistral, LLaMA, etc.) with one API key.
Sign up free at: https://openrouter.ai
"""

import os
import sys
import json
import urllib.request
import urllib.error

sys.path.insert(0, os.path.dirname(__file__))
from config import OPENROUTER_BASE_URL, AI_MODEL

# ── Load API key from .env file ──────────────────────────────────
def _load_api_key() -> str:
    """
    Loads the OPENROUTER_API_KEY from the .env file in the project root.
    Falls back to an environment variable if .env doesn't exist.
    """
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env_path = os.path.join(project_root, ".env")

    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line.startswith("OPENROUTER_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")

    # Fall back to environment variable
    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key:
        raise ValueError(
            "   API key not found!\n"
            "   Create a .env file in your project root with:\n"
            "   OPENROUTER_API_KEY=your_key_here\n"
            "   Get a free key at: https://openrouter.ai"
        )
    return key


def ask_ai_to_fix(error_text: str, source_code: str = "") -> str:
    """
    Sends the error (and optionally source code) to the AI via OpenRouter.
    Returns the AI's full response as a string.

    Parameters:
      error_text  — the error lines from the log
      source_code — the contents of the broken Python file (optional but recommended)
    """
    api_key = _load_api_key()

    # ── Build the prompt ─────────────────────────────────────────
    prompt_parts = [
        "You are a Python debugging expert. I have an error from my application log.",
        "",
        "=== ERROR FROM LOG ===",
        error_text,
        "=== END ERROR ===",
    ]

    if source_code:
        prompt_parts += [
            "",
            "=== SOURCE CODE (the file that has the bug) ===",
            source_code,
            "=== END SOURCE CODE ===",
        ]

    prompt_parts += [
        "",
        "Please do the following:",
        "1. In 2-3 sentences, explain what is causing this error in plain English.",
        "2. Show me the COMPLETE corrected version of the source code with the bug fixed.",
        "3. Wrap the corrected code in a ```python code block.",
        "4. After the code block, add one line starting with 'SUMMARY:' describing what you changed.",
        "",
        "Be concise. Focus on fixing the bug.",
    ]

    prompt = "\n".join(prompt_parts)

    # ── Build the HTTP request ───────────────────────────────────
    payload = {
        "model": AI_MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1500,
        "temperature": 0.2,    # Low temperature = more deterministic, fewer hallucinations
    }

    request_body = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        url=f"{OPENROUTER_BASE_URL}/chat/completions",
        data=request_body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://github.com/auto-error-fixer",   # Optional: shown in OpenRouter dashboard
            "X-Title": "Auto Error Fixer",                           # Optional: shown in OpenRouter dashboard
        },
        method="POST",
    )

    # ── Send the request ─────────────────────────────────────────
    try:
        print(f"  🤖 Asking AI ({AI_MODEL}) to fix the error...")
        with urllib.request.urlopen(req, timeout=60) as response:
            raw = response.read().decode("utf-8")
            data = json.loads(raw)

        # Extract the text from the response
        ai_reply = data["choices"][0]["message"]["content"]
        return ai_reply

    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8") if e.fp else str(e)
        if e.code == 401:
            raise ValueError(
                "❌ Invalid API key. Check your OPENROUTER_API_KEY in .env\n"
                "   Get a key at: https://openrouter.ai"
            )
        elif e.code == 429:
            raise ValueError("❌ Rate limit hit. Wait a moment and try again.")
        else:
            raise ValueError(f"❌ OpenRouter API error {e.code}: {error_body}")

    except urllib.error.URLError as e:
        raise ValueError(f"❌ Network error (are you online?): {e.reason}")


def extract_fixed_code(ai_response: str) -> str | None:
    """
    Pulls the Python code block out of the AI's response.
    Returns the code string, or None if no code block was found.

    Example: if AI response contains:
      ```python
      def foo():
          return 42
      ```
    This returns: "def foo():\n    return 42"
    """
    if "```python" in ai_response:
        start = ai_response.find("```python") + len("```python")
        end = ai_response.find("```", start)
        if end > start:
            return ai_response[start:end].strip()

    # Also handle plain ``` blocks
    if "```" in ai_response:
        start = ai_response.find("```") + 3
        end = ai_response.find("```", start)
        if end > start:
            return ai_response[start:end].strip()

    return None  # No code block found


def extract_summary(ai_response: str) -> str:
    """
    Pulls the SUMMARY: line out of the AI's response for the commit message.
    Returns a fallback string if not found.
    """
    for line in ai_response.splitlines():
        if line.strip().startswith("SUMMARY:"):
            return line.replace("SUMMARY:", "").strip()
    return "AI-suggested bug fix"
