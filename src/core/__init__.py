"""
Core module for agent logic and prompts.
"""

from .agent import create_notion_agent
from .prompts import get_system_prompt

__all__ = ["create_notion_agent", "get_system_prompt"]
