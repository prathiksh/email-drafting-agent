# Email Drafting Agent

A lightweight Python agent that uses OpenAI's API to **analyze incoming emails**
and **generate context-aware draft replies**.

## How it works

```
Email text
    │
    ▼
analyze_email()   →  structured JSON (tone, intent, urgency, key points…)
    │
    ▼
generate_draft()  →  polished reply, signed with your name
```

Two core functions, one convenience wrapper, and a CLI you can run immediately.

---

## Setup

### 1. Prerequisites

- Python 3.9 or later
- An [OpenAI API key](https://platform.openai.com/api-keys)

### 2. Install dependencies

```bash
cd email-drafting-agent
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set your API key

```bash
export OPENAI_API_KEY="sk-..."   # add to ~/.zshrc or ~/.bashrc to persist
```

---

## Usage

### Run with the built-in sample email

```bash
python email_agent.py
```

### Reply to your own email

```bash
python email_agent.py --email-file path/to/email.txt
```

### Show the analysis before the draft

```bash
python email_agent.py --verbose
```

### Sign the reply with a custom name and add extra instructions

```bash
python email_agent.py \
  --email-file email.txt \
  --name "Jordan" \
  --instructions "Politely ask for a two-week extension." \
  --verbose
```

### All CLI flags

| Flag | Default | Description |
|------|---------|-------------|
| `--email-file` | *(sample)* | Path to a `.txt` file with the email |
| `--name` | `Alex` | Name used in the sign-off |
| `--instructions` | *(none)* | Extra guidance for the reply |
| `--verbose` | off | Print the JSON analysis first |

---

## Use as a library

```python
from email_agent import analyze_email, generate_draft, draft_reply

email = """
From: client@example.com
Subject: Invoice overdue

Hi, I haven't received invoice #4821 yet. Could you resend it?
Thanks, Jamie
"""

# One-shot helper
reply = draft_reply(email, your_name="Sam", verbose=True)
print(reply)

# Or use the steps individually
analysis = analyze_email(email)
print(analysis["urgency"])   # e.g. "medium"
print(analysis["key_points"])

draft = generate_draft(email, analysis, your_name="Sam",
                       instructions="Apologize briefly and promise same-day resend.")
print(draft)
```

---

## Configuration

| Variable | Where | Purpose |
|----------|-------|---------|
| `OPENAI_API_KEY` | env | Required — your OpenAI secret key |
| `MODEL` | top of `email_agent.py` | OpenAI model to use (default `gpt-4o-mini`) |

To use a more capable model, open `email_agent.py` and change:

```python
MODEL = "gpt-4o-mini"   # change to "gpt-4o" for higher quality
```

---

## Project structure

```
email-drafting-agent/
├── email_agent.py   # core logic + CLI
├── requirements.txt
└── README.md
```
