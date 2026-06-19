# 🤖 Auto Error Fixer

Automatically watches your log file for errors, asks AI to fix them, and commits the fix to a new Git branch.

---

## 📁 Project Structure

```
auto_error_fixer/
├── auto_fixer/
│   ├── config.py       ← Your settings (edit this first)
│   ├── watcher.py      ← Reads errors from log file
│   ├── ai_fixer.py     ← Calls OpenRouter AI for fix
│   ├── git_helper.py   ← Creates branch + commits fix
│   └── scheduler.py    ← Main file — run this!
├── src/
│   └── main.py         ← Your source code (with sample bugs)
├── app.log             ← Sample log file with errors
├── .env                ← Your API key (never commit this!)
├── .gitignore
└── README.md
```

---

## ⚡ Quick Start (5 steps)

### Step 1 — Install dependencies
```bash
pip install schedule gitpython
```
> `anthropic` and `python-dotenv` are NOT needed — we use OpenRouter directly with built-in Python libraries.

### Step 2 — Get your OpenRouter API key
1. Go to **https://openrouter.ai**
2. Sign up (free)
3. Go to **Keys** → **Create Key**
4. Copy the key

### Step 3 — Add your API key
Open `.env` and replace the placeholder:
```
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxx
```

### Step 4 — Initialize Git (if not already done)
```bash
cd auto_error_fixer
git init
git add .
git commit -m "initial commit"
```

### Step 5 — Run the tool
```bash
python auto_fixer/scheduler.py
```

That's it! The tool will:
- Read `app.log` for errors
- Ask the AI to fix them
- Commit the fix to a new branch like `autofix/20240115-143022`

---

## 📋 After a fix is committed

**See what changed:**
```bash
git diff main autofix/20240115-143022
```

**Merge the fix if it looks good:**
```bash
git checkout main
git merge autofix/20240115-143022
```

**Discard the fix:**
```bash
git branch -D autofix/20240115-143022
```

---

## ⚙️ Configuration

Edit `auto_fixer/config.py` to customize:

| Setting | Default | What it does |
|---|---|---|
| `LOG_FILE_PATH` | `"app.log"` | Path to your log file |
| `SOURCE_FILE_TO_FIX` | `"src/main.py"` | The file to fix |
| `CHECK_INTERVAL_MINUTES` | `1` | How often to check |
| `AUTO_COMMIT` | `True` | `False` = save report only |
| `AI_MODEL` | `mistral-7b-instruct` | AI model to use |

### Free AI models on OpenRouter
| Model | Quality |
|---|---|
| `mistralai/mistral-7b-instruct` | Good (free) |
| `meta-llama/llama-3.1-8b-instruct` | Good (free) |
| `anthropic/claude-3-haiku` | Best (paid) |

---

## 🛡️ Safety Tips

- **Never auto-merge** to `main` — always review the fix first
- Set `AUTO_COMMIT = False` in config.py to only get report files (safest for beginners)
- Your `.env` file is in `.gitignore` — your API key stays private
