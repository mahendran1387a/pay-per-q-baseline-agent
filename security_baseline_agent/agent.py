"""
Security Baseline Multi-Agent System — Agent Definitions
=========================================================
Uses Google ADK framework with PPQ.ai (PayPerQ) as the LLM provider
via LiteLLM's OpenAI-compatible integration.

Architecture:
  root_agent (Primary Orchestrator)
       └── baseline_processor (Supporting Agent)
"""

import os
from pathlib import Path
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from .export_utils import export_baseline

# ---------------------------------------------------------------------------
# Resolve prompt files relative to this file's location
# ---------------------------------------------------------------------------
_PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"

def _load_prompt(filename: str) -> str:
    """Load a prompt text file from the prompts/ directory."""
    prompt_path = _PROMPTS_DIR / filename
    if not prompt_path.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {prompt_path}\n"
            f"Make sure the prompts/ directory is at the project root."
        )
    return prompt_path.read_text(encoding="utf-8").strip()


PRIMARY_PROMPT = _load_prompt("primary_prompt.txt")
SUPPORTING_PROMPT = _load_prompt("supporting_prompt.txt")

# ---------------------------------------------------------------------------
# Model configuration — PPQ.ai via LiteLLM (OpenAI-compatible)
# ---------------------------------------------------------------------------
# LiteLLM uses OPENAI_API_KEY env var automatically for auth.
# The api_base points to PPQ.ai's OpenAI-compatible chat endpoint.

PPQ_MODEL = LiteLlm(
    model="openai/claude-opus-4.5",
    api_base="https://api.ppq.ai",
)

# ---------------------------------------------------------------------------
# Supporting Agent  —  Baseline Processor
# ---------------------------------------------------------------------------
# Receives a Task Packet JSON, generates a security baseline using
# CIS, NIST, ISO 27001, Zero Trust — returns structured JSON with detailed fields.

baseline_processor = LlmAgent(
    name="baseline_processor",
    model=PPQ_MODEL,
    description=(
        "Supporting agent that receives a Task Packet JSON and generates "
        "a complete security baseline with rationale and implementation details. "
        "Returns structured JSON only."
    ),
    instruction=SUPPORTING_PROMPT,
)

# ---------------------------------------------------------------------------
# Primary Agent (root_agent)  —  Orchestrator
# ---------------------------------------------------------------------------
# Interacts with the user, collects requirements, delegates to processor,
# calls export_baseline tool, and formats output as detailed tables.

root_agent = LlmAgent(
    name="primary_orchestrator",
    model=PPQ_MODEL,
    description=(
        "Primary orchestration agent that interacts with users to collect "
        "technology security baseline requirements, validates completeness, "
        "delegates to baseline_processor, and generates downloadable reports."
    ),
    instruction=PRIMARY_PROMPT,
    sub_agents=[baseline_processor],
    tools=[export_baseline],
)
