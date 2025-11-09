"""
Main entry point for the Notion AI Agent CLI.

This module provides a simple command-line interface for interacting with
the Notion agent. Users can type queries in natural language, and the agent
will perform the appropriate Notion operations.
"""

import sys
from typing import Optional

from .core.agent import create_notion_agent
from .config import get_settings


def print_banner():
    """Print a welcome banner for the CLI."""
    banner = """
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║             Notion AI Agent CLI                          ║
║                                                          ║
║  Ask me to help you manage your Notion workspace!       ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝

Commands:
  - Type your query in natural language
  - Type 'exit' or 'quit' to end the session
  - Type 'help' for example queries

Examples:
  • "Search for my project plan"
  • "What's in the 'Meeting Notes' page?"
  • "Show me all tasks with status 'In Progress'"
  • "Create a new task called 'Review code' with status 'To Do'"
  • "Update task ID abc123 to status 'Done'"
  • "Add a note to page xyz789 saying 'Meeting rescheduled'"

"""
    print(banner)


def print_help():
    """Print help information with example queries."""
    help_text = """
Example Queries:
================

Searching:
  • "Find pages about 'Q1 Planning'"
  • "Search for database called 'Tasks'"

Reading:
  • "What's written in page ID abc123?"
  • "Show me the content of the 'Weekly Report' page"

Querying Databases:
  • "List all items in database xyz789"
  • "Show me tasks where Status is 'In Progress'"
  • "Find all projects with Priority 'High'"

Creating Items:
  • "Add a task 'Finish report' with status 'To Do' to database abc123"
  • "Create a new project called 'Website Redesign' with priority 'High'"

Updating Items:
  • "Update page abc123 status to 'Done'"
  • "Change the priority of task xyz789 to 'Low'"

Appending Content:
  • "Add 'Next meeting: Friday 3pm' to page abc123"
  • "Append these notes to the project page: [your notes]"

Tips:
  • The agent will search for pages/databases if you don't have IDs
  • You can use natural language - the agent understands context
  • Be specific about which database or page you want to work with
"""
    print(help_text)


def run_interactive_mode():
    """
    Run the agent in interactive CLI mode.

    This function creates an agent and enters a loop where users can
    type queries and receive responses until they choose to exit.
    """
    try:
        # Validate configuration
        settings = get_settings()
        print(f"✓ Configuration loaded")
        print(f"✓ LLM Provider: {settings.llm_provider}")
        print(f"✓ Model: {settings.llm_model}")
        print()

    except Exception as e:
        print(f"❌ Configuration Error: {e}")
        print("\nPlease make sure:")
        print("1. You have a .env file with NOTION_API_KEY and LLM_API_KEY")
        print("2. Copy .env.example to .env and fill in your keys")
        sys.exit(1)

    try:
        print("Initializing agent...")
        agent = create_notion_agent(verbose=False)
        print("✓ Agent ready!\n")

    except Exception as e:
        print(f"❌ Error creating agent: {e}")
        sys.exit(1)

    print_banner()

    # Main interaction loop
    while True:
        try:
            # Get user input
            user_input = input("\n🤖 You: ").strip()

            if not user_input:
                continue

            # Check for exit commands
            if user_input.lower() in ["exit", "quit", "q"]:
                print("\n👋 Goodbye! Thanks for using Notion AI Agent.")
                break

            # Check for help command
            if user_input.lower() in ["help", "h", "?"]:
                print_help()
                continue

            # Check for clear history command
            if user_input.lower() in ["clear", "reset", "新对话"]:
                agent.clear_history()
                print("\n✅ 对话历史已清除，开始新对话！")
                continue

            # Process the query with the agent
            print("\n🔄 Processing...")

            result = agent.invoke({"input": user_input})
            output = result.get("output", "")

            print(f"\n✅ Agent: {output}")

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye! Thanks for using Notion AI Agent.")
            break

        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again or type 'help' for examples.")


def run_single_query(query: str, verbose: bool = False) -> Optional[str]:
    """
    Run a single query without entering interactive mode.

    Args:
        query: The query to execute
        verbose: Whether to print agent reasoning

    Returns:
        Optional[str]: The agent's response, or None if an error occurred
    """
    try:
        agent = create_notion_agent(verbose=verbose)
        result = agent.invoke({"input": query})
        return result.get("output", "")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return None


def main():
    """
    Main entry point for the CLI application.

    Supports two modes:
    1. Interactive mode (default): Run without arguments
    2. Single query mode: Run with a query as argument

    Usage:
        python -m src.main                    # Interactive mode
        python -m src.main "your query here"  # Single query mode
    """
    # Check if a query was provided as command-line argument
    if len(sys.argv) > 1:
        # Single query mode
        query = " ".join(sys.argv[1:])
        print(f"Query: {query}\n")

        response = run_single_query(query, verbose=True)

        if response:
            print(f"\nResponse: {response}")
        else:
            sys.exit(1)

    else:
        # Interactive mode
        run_interactive_mode()


if __name__ == "__main__":
    main()
