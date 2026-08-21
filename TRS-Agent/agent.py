"""
agent.py
--------
Builds the LangChain chat agent.

The agent has exactly ONE tool: get_fraud_insights. That's the whole
safety design -- the agent has no other way to learn anything about the
fraud data, so it can only ever "see" the aggregate numbers that
insights.py + redact.py produce. It never sees a raw CSV row.
"""

import json
import os

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_anthropic import ChatAnthropic

from insights import CATEGORY_FUNCTIONS
from redact import redact

# Talks to Anthropic directly -- no OpenRouter in the loop. "claude-sonnet-5"
# is the current Sonnet-tier model id on Anthropic's API as of writing. If
# this ever 404s because a newer generation has replaced it, check
# https://platform.claude.com/docs/en/about-claude/models/overview for the
# current id and update this constant (or set ANTHROPIC_MODEL in .env
# instead of changing code).
DEFAULT_MODEL = "claude-sonnet-5"

SYSTEM_PROMPT = """You are a fraud-insights assistant for TRS.

You can only answer using the get_fraud_insights tool -- you have no
other source of information about fraud data. The tool only ever
returns aggregate numbers (rates, totals, trends), never individual
records, names, or IDs.

If someone asks about a specific person, vendor, or record, explain
that you only have aggregate-level insight, not record-level detail.

The categories you can help with are: procurement, pension, paper.
"""


@tool
def get_fraud_insights(category: str) -> str:
    """
    Get high-level fraud insights for one category.

    category must be exactly one of: "procurement", "pension", "paper".

    Returns aggregate numbers only (fraud rate, dollar exposure, pattern
    breakdown, monthly trend) -- never a raw record, name, or ID.
    """
    if category not in CATEGORY_FUNCTIONS:
        return f"Unknown category '{category}'. Valid categories: procurement, pension, paper."

    raw_insights = CATEGORY_FUNCTIONS[category]()
    safe_insights = redact(raw_insights)
    return json.dumps(safe_insights)


def build_agent():
    """
    Create and return the runnable agent (a compiled LangChain graph).

    Call `.invoke({"messages": [...]})` on it to ask a question -- see
    main.py for how the chat loop does this.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key."
        )
    model_name = os.environ.get("ANTHROPIC_MODEL", DEFAULT_MODEL)

    llm = ChatAnthropic(
        api_key=api_key,
        model=model_name,
        # Anthropic's API requires max_tokens to be set explicitly. 1024
        # is plenty for a plain-English summary of some aggregate numbers.
        max_tokens=1024,
    )

    return create_agent(
        model=llm,
        tools=[get_fraud_insights],
        system_prompt=SYSTEM_PROMPT,
    )
