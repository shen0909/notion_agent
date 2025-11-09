"""
Services module for external API clients.
"""

from .notion_client import get_notion_client

__all__ = ["get_notion_client"]
