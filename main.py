"""
Security Baseline Agent — CLI Runner
======================================
A simple interactive command-line runner for testing the multi-agent
system without the ADK Dev UI (adk web).

Usage:
    python main.py
"""

import asyncio
import os
from dotenv import load_dotenv

# Load .env BEFORE importing agent (so OPENAI_API_KEY is available)
load_dotenv()

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from security_baseline_agent.agent import root_agent


async def main():
    """Run an interactive CLI session with the Primary Orchestrator agent."""

    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name="security_baseline_agent",
        session_service=session_service,
    )

    # Create a session
    session = await session_service.create_session(
        app_name="security_baseline_agent",
        user_id="cli_user",
    )

    print("=" * 70)
    print("  Security Baseline Generator  (ADK + PPQ.ai)")
    print("  Model: claude-opus-4.5 via https://api.ppq.ai")
    print("=" * 70)
    print()
    print("Describe the technology you need a security baseline for.")
    print("Type 'quit' or 'exit' to end the session.")
    print()

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit"):
            print("Goodbye!")
            break

        # Build a user message content
        content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_input)],
        )

        print()

        # Run the agent and stream events
        final_response = ""
        async for event in runner.run_async(
            user_id="cli_user",
            session_id=session.id,
            new_message=content,
        ):
            # Check if this event has a text response from an agent
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        # Show which agent is speaking
                        agent_name = event.author or "Agent"
                        final_response = part.text

        # Print the final agent response
        if final_response:
            print(f"Agent: {final_response}")
        print()


if __name__ == "__main__":
    asyncio.run(main())
