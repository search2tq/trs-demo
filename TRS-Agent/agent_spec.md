# TRS-Agent — Fraud Insights Chat Agent — Spec

_Draft — please flag anything that's off before this is treated as final._

## Overview

A local, conversational Python agent that lets you ask natural-language questions about the synthetic fraud test data in this project (`procurement_fraud.csv`, `pension_fraud.csv`, `paper_fraud.csv`) and get back high-level, LLM-phrased answers — fraud rates, dollar exposure, top patterns, trends — without ever handing the LLM raw rows or PII-bearing fields. It's built with LangChain as a tool-calling agent, talks to Claude directly via the Anthropic API, and runs locally with plain Python commands (no build tool required).

_Updated after initial build: originally spec'd to route through OpenRouter, but switched to calling the Anthropic API directly once it turned out you already have Anthropic API access — one less service in the chain, and avoids OpenRouter-specific credit-reservation billing quirks. Also built with a single unified `get_fraud_insights(category)` tool rather than three separate per-category tools, since that's what ended up in the actual code. The Makefile originally spec'd here was dropped after `make` turned out not to be available in your environment — everything runs as direct Python commands instead._

The core design idea: the LLM is not a data-reasoning engine here. It has exactly one tool available, `get_fraud_insights`, which does all the real computation in deterministic Python from the CSVs and returns only pre-aggregated, allowlisted numbers. The LLM's job is (1) figuring out which category/metric the user is asking about and calling the tool correctly, and (2) turning the tool's JSON output into a readable answer. It never sees a CSV row, a name, an account number, or free-text notes.

## Goals

- Interactive CLI chat: ask questions, get conversational answers, follow-ups work ("what about pension?" after asking about procurement).
- A real aggregation layer that computes genuine stats from the three CSVs (not fabricated numbers).
- A privacy/redaction layer sitting between aggregation and the LLM. For this demo it is **explicitly a mock**: it enforces a fixed allowlist of already-safe aggregate fields and logs a line showing where real PII-detection logic would plug in later — it does not implement actual PII scanning.
- Session-level conversation memory (multi-turn within one run of `main.py`).
- Local setup and run via direct Python commands, reusing the `.venv` already present in this folder.
- A small pytest suite that locks in the aggregation math and proves the redaction stub never forwards a non-allowlisted field.

## Non-goals

- No production-grade PII detection/redaction (NER models, regex scrubbing, audit trails). The redaction layer is a stub by explicit request — real implementation is future work.
- No web UI — command-line only.
- No offline/dry-run mode. Every question goes through the LLM: it's used both to interpret the question and to present the answer, so each turn makes an Anthropic API call by design.
- Not wired into a real production fraud system — operates only on the synthetic CSVs already in this project.
- No chat history persisted across separate runs of `main.py` (memory is per-session only — see open questions).
- No auth/user management — single local user, single machine.

## Users / stakeholders

Single user (Khan), running this locally as a demo/prototype of the "insights-only, no raw data to the LLM" pattern before any of it touches real TRS data.

## Requirements

1. **Data layer** — load the three CSVs (`procurement_fraud.csv`, `pension_fraud.csv`, `paper_fraud.csv`) from the project folder using pandas.
2. **Aggregation layer (real)** — for each category, compute: fraud rate (overall and by `fraud_pattern`), total/average dollar exposure of fraudulent records, monthly trend (record count and fraud count per month across the 3-month window), and counts by `department` (procurement/paper) or `status` (pension). Output is always a summary object — never a row-level record.
3. **Redaction layer (mock)** — takes the aggregation output, passes it through a hardcoded `ALLOWED_FIELDS` allowlist, logs `[REDACTION STUB] would scan for PII here` (or similar), and returns the payload unchanged since the aggregation layer never produces PII-bearing fields in the first place. Clearly commented as a stub with a docstring describing what a real implementation would need to add.
4. **LangChain tool** — a single tool, `get_fraud_insights(category: Literal["procurement", "pension", "paper"], metric: Optional[str])`, wrapping steps 2–3, exposed to the agent.
5. **Agent** — a LangChain tool-calling agent (`create_agent`) backed by `ChatAnthropic`, with session-scoped memory (the running message list is passed back in each turn) so follow-up questions resolve correctly.
6. **CLI** — `python main.py` starts an interactive REPL: prompt → question → agent call → printed answer; `exit`/`quit`/Ctrl+C ends the session.
7. **Config** — `.env` holds `ANTHROPIC_API_KEY` (required) and `ANTHROPIC_MODEL` (optional, defaults to a preset Claude model id), loaded via `python-dotenv`.
8. **Setup/run commands** — `pip install -r requirements.txt` (installs deps into the existing `.venv`), `python main.py` (runs the chat REPL), `python -m pytest -v` (runs the tests).

## Non-functional requirements

- **Security (the main point of this project)**: the aggregation layer's output must never include `beneficiary_name`, `vendor_name`, `approver_name`, `submitted_by`, `bank_account_last4`, `document_id`, `record_id`, `date_of_birth`, or the free-text `notes` column (which may contain identifying detail) — in any form, aggregate or otherwise. This boundary is enforced structurally by what the aggregation functions choose to compute and return, not by the (mocked) redaction step — worth being clear-eyed that the stub is a visual/logging placeholder, not the actual safety mechanism, in this version.
- **Performance**: trivial — ~300 rows/file, everything local; no scale concerns.
- **Cost**: each chat turn makes one Anthropic API call; negligible for demo use.

## Data & interfaces

- Inputs: the three existing CSVs in this folder, per the schema in `spec.md`.
- Outputs: natural-language answers printed to the terminal.
- External dependency: the Anthropic API, authenticated via `ANTHROPIC_API_KEY` (a separate, pay-as-you-go account from a claude.ai chat subscription).

## Edge cases & error handling

- Missing/renamed CSV columns → aggregation layer raises a clear error naming the missing column, rather than silently mis-aggregating.
- Anthropic API call fails/times out → REPL prints a friendly error and lets the user try again, rather than crashing.
- `.env` missing or `ANTHROPIC_API_KEY` unset → `python main.py` fails fast with a clear message telling the user to set it.
- User asks about something outside the three categories (e.g. "payroll fraud") → agent should say that's out of scope rather than guessing.
- User asks for record-level/individual detail (e.g. "who is John Doe") → the tool structurally cannot return that; the agent should say it only has aggregate-level insight, not attempt an answer.

## Success / acceptance criteria

- `pip install -r requirements.txt` then `python main.py` works locally against the existing `.venv`.
- Asking about each of the three categories returns a coherent, LLM-phrased summary sourced only from the aggregation layer's output.
- Follow-up questions within a session correctly use conversation memory (e.g., a bare "what about pension?" after a procurement question is understood in context).
- `python -m pytest -v` passes: aggregation math is verified against known values in the CSVs, and a test confirms the redaction stub's output never contains a non-allowlisted field.
- Manual/log inspection confirms no raw CSV row or PII-bearing field ever appears in what's sent to the LLM.

## Constraints & dependencies

- Reuses the `.venv` already present in this folder (Python 3.14) — nothing here recreates it.
- Key dependencies: `langchain`, `langchain-anthropic`, `python-dotenv`, `pandas`, `pytest`.
- Requires an Anthropic API key with its own credits (from console.anthropic.com, user-supplied); default model is `claude-sonnet-5`, overridable via `ANTHROPIC_MODEL`.
- CSVs and all project code live in this same project folder.

## Open questions & assumptions

- **Default model**: using `claude-sonnet-5` as the default `ANTHROPIC_MODEL` unless you'd rather pin a different Claude model — trivial to change via `.env`. If this id is ever retired, check https://platform.claude.com/docs/en/about-claude/models/overview for the current one.
- **Memory persistence**: assuming conversation memory lives only for the duration of one `python main.py` run and isn't saved to disk between runs. Say the word if you want history to persist across sessions.
- **"Safe field" definition**: assuming the allowlist is the aggregate fields listed under Non-functional requirements above (rates, totals, trends, category/department counts) and nothing else. Flag if your definition of "safe to aggregate" differs.
- **Python version**: assuming Python 3.14, matching the existing `.venv`. Flag if a different interpreter is intended.
- **No dry-run mode**: per your answer, every turn goes through the LLM for both understanding and presentation — there's no offline inspection path in this version.
