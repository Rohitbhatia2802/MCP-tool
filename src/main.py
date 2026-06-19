import json

# ── Bug 1: IndexError ─────────────────────────────────────────────
# This function now checks if 'index' is within the bounds of the list.
def get_users(index):
    user_list = ["alice", "bob", "charlie"]
    if index < len(user_list):  # Add bounds check
        result = user_list[index]
    else:
        result = "Index out of range"
    return result


# ── Bug 2: JSONDecodeError ────────────────────────────────────────
# This function now handles empty or invalid JSON strings by catching the exception.
def load_config(config_str):
    try:
        config = json.loads(config_str)  # Wrap in try/except block
        return config
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        return None


# ── App entry point ───────────────────────────────────────────────
if __name__ == "__main__":
    print("App started")
    print(get_users(0))
    print(load_config('{"debug": true}'))