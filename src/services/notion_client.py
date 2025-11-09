"""
Notion Client Service.
Provides an authenticated Notion client instance.
"""

from notion_client import Client
from typing import Optional

from ..config import get_settings


# Global client instance
_notion_client: Optional[Client] = None


def get_notion_client() -> Client:
    """
    Get or create the global Notion client instance.

    Returns:
        Client: An authenticated Notion client

    Raises:
        ValueError: If NOTION_API_KEY is not set
    """
    global _notion_client

    if _notion_client is None:
        settings = get_settings()

        if not settings.notion_api_key:
            raise ValueError(
                "NOTION_API_KEY is not set. Please check your .env file."
            )

        _notion_client = Client(auth=settings.notion_api_key)

    return _notion_client


def reset_notion_client() -> None:
    """
    Reset the global Notion client instance.
    Useful for testing or when credentials change.
    """
    global _notion_client
    _notion_client = None
