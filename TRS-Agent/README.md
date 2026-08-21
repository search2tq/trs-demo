# TRS-Agent

A local chat agent that answers high-level questions about the fraud test
data in this folder (procurement, pension, paper fraud) without ever
showing raw data to the LLM. See `agent_spec.md` for the full design --
this file is just "how do I run it."

## How it works, in plain terms

1. **`insights.py`** reads the three CSVs and computes aggregate numbers
   only -- fraud rate, dollar totals, pattern counts, monthly trend.
   Never a single row, name, or ID. This is the only file that touches
   the raw data.
2. **`redact.py`** is a mock privacy filter that double-checks only
   safe fields get through, and logs a line showing where real
   PII-detection would run. It's a stub for this demo, not real
   protection -- see the comment at the top of that file.
3. **`agent.py`** wires those two into one LangChain tool and hands it
   to a Claude model (reached directly via the Anthropic API) that can
   call the tool and answer your questions in plain English. It has no
   other way to get information.
4. **`main.py`** is the chat loop you actually run.

There are no classes and no extra layers here -- five small files, each
doing one obvious thing. Start at `main.py` and follow the imports if
you want to trace how a question turns into an answer.

## Setup

1. Copy `.env.example` to `.env` and paste in your Anthropic API key
   (get one at https://console.anthropic.com -- note this is separate
   from a claude.ai chat subscription; it's pay-as-you-go API billing).
2. Install dependencies into the existing `.venv`:
   - Windows: `.venv\Scripts\pip.exe install -r requirements.txt`
   - Mac/Linux: `.venv/bin/pip install -r requirements.txt`
3. Start the chat agent:
   - Windows: `.venv\Scripts\python.exe main.py`
   - Mac/Linux: `.venv/bin/python main.py`

Then just type a question, e.g. "what's our pension fraud rate?" or
"what about procurement?" as a follow-up. Type `exit` to leave.

## Other commands

- Run the tests: `.venv\Scripts\python.exe -m pytest -v` (Windows) or
  `.venv/bin/python -m pytest -v` (Mac/Linux) -- checks the aggregation
  math and the redaction allowlist.

## Files

| File | What it does |
|---|---|
| `main.py` | Run this to start chatting |
| `insights.py` | Real aggregation logic -- the only file that touches the CSVs |
| `redact.py` | Mock privacy filter (stub -- see comments at the top) |
| `agent.py` | LangChain agent + the one tool it's allowed to use |
| `tests/` | pytest tests for `insights.py` and `redact.py` |
| `agent_spec.md` | Full project spec |
| `*.csv` | The synthetic fraud test data |

## Try it without the LLM

`python insights.py` prints the raw aggregate summaries for all three
categories directly to your terminal -- useful for sanity-checking the
numbers without spending an API call.
