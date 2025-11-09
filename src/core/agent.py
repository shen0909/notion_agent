"""
Agent creation and configuration for the Notion AI Agent.
"""

from typing import Optional
from langchain.agents import AgentExecutor, create_react_agent
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

from ..config import get_settings
from ..tools.notion_tools import get_all_notion_tools
from .prompts import get_agent_prompt_template


def create_llm():
    """
    Create and configure the LLM based on settings.

    Returns:
        BaseChatModel: Configured LLM instance (OpenAI or Anthropic)

    Raises:
        ValueError: If unsupported LLM provider is specified
    """
    settings = get_settings()

    provider = settings.llm_provider.lower()

    if provider == "openai":
        return ChatOpenAI(
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens,
            api_key=settings.llm_api_key,
        )

    elif provider == "anthropic":
        return ChatAnthropic(
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens,
            api_key=settings.llm_api_key,
        )

    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider}. "
            f"Supported providers: openai, anthropic"
        )


def create_notion_agent(
    verbose: bool = True,
    max_iterations: Optional[int] = 15,
    max_execution_time: Optional[float] = None,
) -> AgentExecutor:
    """
    Create a LangChain agent configured for Notion operations.

    This function assembles all components:
    - LLM (from config)
    - Notion tools
    - System prompt
    - Agent executor with ReAct framework

    Args:
        verbose: Whether to print agent thoughts and actions (default: True)
        max_iterations: Maximum number of iterations for the agent (default: 15)
        max_execution_time: Maximum execution time in seconds (default: None)

    Returns:
        AgentExecutor: Configured agent ready to handle user queries

    Example:
        >>> agent = create_notion_agent()
        >>> result = agent.invoke({"input": "Search for my project plan"})
        >>> print(result["output"])
    """
    # Initialize LLM
    llm = create_llm()

    # Get all Notion tools
    tools = get_all_notion_tools()

    # Get prompt template
    prompt = get_agent_prompt_template()

    # Create the ReAct agent
    agent = create_react_agent(
        llm=llm,
        tools=tools,
        prompt=prompt,
    )

    # Create the agent executor
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=verbose,
        max_iterations=max_iterations,
        max_execution_time=max_execution_time,
        handle_parsing_errors=True,
        return_intermediate_steps=False,
    )

    return agent_executor


def run_agent_query(query: str, verbose: bool = True) -> str:
    """
    Convenience function to run a single query through the agent.

    Args:
        query: The user's question or request
        verbose: Whether to print agent reasoning

    Returns:
        str: The agent's response

    Example:
        >>> response = run_agent_query("Find all tasks with status 'In Progress'")
        >>> print(response)
    """
    agent = create_notion_agent(verbose=verbose)

    result = agent.invoke({"input": query})

    return result.get("output", "")
