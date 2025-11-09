"""
Notion Tools for LangChain Agent.

This module contains all the tools that the AI agent can use to interact with Notion.
Each tool is decorated with @tool and includes comprehensive docstrings that help
the agent understand when and how to use them.
"""

import json
from typing import Any, Dict, List
from langchain.tools import tool

from ..services.notion_client import get_notion_client


# ============================================================================
# Helper Functions for Property Conversion
# ============================================================================


def convert_simple_properties_to_notion(
    properties_dict: Dict[str, Any], database_id: str = None
) -> Dict[str, Any]:
    """
    Convert a simple properties dictionary to Notion API format.

    Args:
        properties_dict: Simple dict like {"Name": "Task 1", "Status": "In Progress"}
        database_id: Optional database ID to fetch schema for smart conversion

    Returns:
        Notion API formatted properties object
    """
    notion_properties = {}

    for key, value in properties_dict.items():
        if value is None or value == "":
            continue

        # Detect property type based on value
        if isinstance(value, bool):
            # Checkbox property
            notion_properties[key] = {"checkbox": value}

        elif isinstance(value, (int, float)):
            # Number property
            notion_properties[key] = {"number": value}

        elif isinstance(value, str):
            # Try to intelligently determine the type
            # For now, we'll use heuristics based on common patterns

            # Check if it looks like a date (YYYY-MM-DD)
            if len(value) == 10 and value.count("-") == 2:
                try:
                    # Simple date validation
                    parts = value.split("-")
                    if len(parts[0]) == 4 and len(parts[1]) == 2 and len(parts[2]) == 2:
                        notion_properties[key] = {"date": {"start": value}}
                        continue
                except:
                    pass

            # Check if it's a title property (common patterns)
            if key.lower() in ["title", "name", "名称", "标题"]:
                notion_properties[key] = {
                    "title": [{"type": "text", "text": {"content": value}}]
                }
            # Default to rich_text for most strings
            else:
                # Could be Select, Multi-select, or Rich Text
                # Default to rich_text, but mark common select patterns
                if key.lower() in ["status", "priority", "type", "category", "状态", "类型"]:
                    # Likely a Select property
                    notion_properties[key] = {"select": {"name": value}}
                else:
                    # Rich text property
                    notion_properties[key] = {
                        "rich_text": [{"type": "text", "text": {"content": value}}]
                    }

        elif isinstance(value, list):
            # Multi-select or relation
            if all(isinstance(item, str) for item in value):
                notion_properties[key] = {
                    "multi_select": [{"name": item} for item in value]
                }

    return notion_properties


def blocks_to_text(blocks: List[Dict[str, Any]]) -> str:
    """
    Convert Notion blocks to readable text format.

    Args:
        blocks: List of Notion block objects

    Returns:
        Formatted text content
    """
    text_parts = []

    for block in blocks:
        block_type = block.get("type", "")

        if block_type == "paragraph":
            text = extract_rich_text(block["paragraph"].get("rich_text", []))
            if text:
                text_parts.append(text)

        elif block_type == "heading_1":
            text = extract_rich_text(block["heading_1"].get("rich_text", []))
            if text:
                text_parts.append(f"\n# {text}\n")

        elif block_type == "heading_2":
            text = extract_rich_text(block["heading_2"].get("rich_text", []))
            if text:
                text_parts.append(f"\n## {text}\n")

        elif block_type == "heading_3":
            text = extract_rich_text(block["heading_3"].get("rich_text", []))
            if text:
                text_parts.append(f"\n### {text}\n")

        elif block_type == "bulleted_list_item":
            text = extract_rich_text(block["bulleted_list_item"].get("rich_text", []))
            if text:
                text_parts.append(f"• {text}")

        elif block_type == "numbered_list_item":
            text = extract_rich_text(block["numbered_list_item"].get("rich_text", []))
            if text:
                text_parts.append(f"1. {text}")

        elif block_type == "to_do":
            text = extract_rich_text(block["to_do"].get("rich_text", []))
            checked = block["to_do"].get("checked", False)
            checkbox = "[x]" if checked else "[ ]"
            if text:
                text_parts.append(f"{checkbox} {text}")

        elif block_type == "code":
            text = extract_rich_text(block["code"].get("rich_text", []))
            language = block["code"].get("language", "")
            if text:
                text_parts.append(f"\n```{language}\n{text}\n```\n")

        elif block_type == "quote":
            text = extract_rich_text(block["quote"].get("rich_text", []))
            if text:
                text_parts.append(f"> {text}")

    return "\n".join(text_parts)


def extract_rich_text(rich_text_array: List[Dict[str, Any]]) -> str:
    """
    Extract plain text from Notion rich text array.

    Args:
        rich_text_array: Array of rich text objects

    Returns:
        Plain text string
    """
    return "".join([rt.get("plain_text", "") for rt in rich_text_array])


def extract_property_value(prop: Dict[str, Any]) -> Any:
    """
    Extract value from a Notion property object.

    Args:
        prop: Notion property object

    Returns:
        Extracted value in simple format
    """
    prop_type = prop.get("type", "")

    if prop_type == "title":
        return extract_rich_text(prop["title"])
    elif prop_type == "rich_text":
        return extract_rich_text(prop["rich_text"])
    elif prop_type == "number":
        return prop.get("number")
    elif prop_type == "select":
        select = prop.get("select")
        return select.get("name") if select else None
    elif prop_type == "multi_select":
        return [item.get("name") for item in prop.get("multi_select", [])]
    elif prop_type == "date":
        date = prop.get("date")
        return date.get("start") if date else None
    elif prop_type == "checkbox":
        return prop.get("checkbox")
    elif prop_type == "url":
        return prop.get("url")
    elif prop_type == "email":
        return prop.get("email")
    elif prop_type == "phone_number":
        return prop.get("phone_number")
    else:
        return str(prop)


# ============================================================================
# LangChain Tools
# ============================================================================


@tool
def search_notion(query: str) -> str:
    """
    Search for pages or databases in Notion by title.

    This tool searches across all accessible Notion pages and databases,
    returning those whose titles match the query string.

    Args:
        query: The search term to look for in page/database titles.
               Example: "Project Plan" or "Tasks"

    Returns:
        A JSON string containing a list of results. Each result includes:
        - id: The unique identifier of the page/database
        - title: The title of the page/database
        - object_type: Either "page" or "database"
        - url: The URL to access it in Notion

    Example:
        >>> search_notion("Project")
        '[{"id": "abc123", "title": "Project Plan", "object_type": "page", "url": "..."}]'

    Use this tool when you need to:
    - Find a specific page or database by name
    - List available databases before querying them
    - Get page IDs for further operations
    """
    try:
        client = get_notion_client()

        response = client.search(
            query=query,
            filter={"property": "object", "value": "page"}
            if query else None,
        )

        results = []
        for item in response.get("results", []):
            obj_type = item.get("object", "")

            # Extract title based on object type
            title = ""
            if obj_type == "page":
                properties = item.get("properties", {})
                for prop_name, prop_value in properties.items():
                    if prop_value.get("type") == "title":
                        title = extract_rich_text(prop_value.get("title", []))
                        break

            elif obj_type == "database":
                title_array = item.get("title", [])
                title = extract_rich_text(title_array)

            results.append({
                "id": item.get("id", ""),
                "title": title,
                "object_type": obj_type,
                "url": item.get("url", ""),
            })

        return json.dumps(results, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


@tool
def get_page_content(page_id: str) -> str:
    """
    Retrieve the complete content of a Notion page as readable text.

    This tool fetches all blocks (paragraphs, headings, lists, etc.) from a page
    and converts them into a Markdown-like text format.

    Args:
        page_id: The unique ID of the Notion page (with or without dashes)

    Returns:
        A string containing the full page content in readable format,
        with Markdown-style formatting for headings, lists, etc.

    Example:
        >>> get_page_content("abc123-def456-...")
        '# Meeting Notes\\n\\nDiscussed project timeline...\\n\\n• Action item 1'

    Use this tool when you need to:
    - Read the contents of a page
    - Extract information from meeting notes or documents
    - Understand what's written in a specific page
    """
    try:
        client = get_notion_client()

        # Remove dashes from page_id if present
        page_id = page_id.replace("-", "")

        response = client.blocks.children.list(block_id=page_id)
        blocks = response.get("results", [])

        # Convert blocks to text
        content = blocks_to_text(blocks)

        if not content:
            return "Page is empty or contains no readable content."

        return content

    except Exception as e:
        return f"Error retrieving page content: {str(e)}"


@tool
def query_database(
    database_id: str,
    filter_property: str = None,
    filter_value: str = None
) -> str:
    """
    Query a Notion database with optional filtering.

    This tool retrieves entries from a database, optionally filtering by
    a single property. It supports filtering on Select, Title, and Text properties.

    IMPORTANT: If filtering fails or you need to find specific items,
    call this tool WITHOUT filter parameters first to get all items,
    then search through the results manually.

    Args:
        database_id: The unique ID of the Notion database
        filter_property: (Optional) The name of the property to filter by.
                        Example: "Status", "Name", "Priority"
                        Leave empty to get ALL items from the database
        filter_value: (Optional) The value to filter for.
                     Example: "In Progress", "High Priority"

    Returns:
        A JSON string containing a list of matching pages. Each includes:
        - id: The page ID
        - properties: A simplified dict of property names and values
        - url: The URL to the page

    Example:
        >>> query_database("db123")  # Get all items
        >>> query_database("db123", "Status", "In Progress")  # Filter by status

    Use this tool when you need to:
    - List all items in a database (don't provide filter parameters)
    - Find items with specific property values (provide filter parameters)
    - Get an overview of database contents
    """
    try:
        client = get_notion_client()

        # Remove dashes from database_id if present
        database_id = database_id.replace("-", "")

        # Build filter if provided
        filter_obj = None
        if filter_property and filter_value:
            # Try different filter types based on common patterns
            if filter_property.lower() in ["status", "priority", "type", "category"]:
                # Select property
                filter_obj = {
                    "property": filter_property,
                    "select": {"equals": filter_value}
                }
            elif filter_property.lower() in ["title", "name", "名称"]:
                # Title property
                filter_obj = {
                    "property": filter_property,
                    "title": {"contains": filter_value}
                }
            else:
                # Default to rich_text
                filter_obj = {
                    "property": filter_property,
                    "rich_text": {"contains": filter_value}
                }

        # Query the database (使用 data_sources.query 而不是 databases.query)
        query_params = {}
        if filter_obj:
            query_params["filter"] = filter_obj

        response = client.data_sources.query(data_source_id=database_id, **query_params)

        results = []
        for page in response.get("results", []):
            # Extract properties
            properties = {}
            for prop_name, prop_value in page.get("properties", {}).items():
                extracted = extract_property_value(prop_value)
                if extracted is not None:
                    properties[prop_name] = extracted

            results.append({
                "id": page.get("id", ""),
                "properties": properties,
                "url": page.get("url", ""),
            })

        return json.dumps(results, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


@tool
def add_item_to_database(database_id: str, properties_dict_json: str) -> str:
    """
    Add a new item (page) to a Notion database.

    This tool creates a new entry in a database with the specified properties.
    It intelligently converts simple property values to the correct Notion format.

    Args:
        database_id: The unique ID of the target database
        properties_dict_json: A JSON string with property names and values.
                             Format: '{"Name": "New Task", "Status": "To Do", "Priority": 5}'

    Supported property types:
    - Title/Name: Use string value
    - Select (Status, Priority, etc.): Use string value
    - Rich Text: Use string value
    - Number: Use integer or float
    - Checkbox: Use boolean (true/false)
    - Date: Use ISO format string "YYYY-MM-DD"
    - Multi-select: Use list of strings ["tag1", "tag2"]

    Returns:
        A JSON string with:
        - id: The ID of the newly created page
        - url: The URL to access it
        - message: Success message

    Example:
        >>> add_item_to_database("db123", '{"Name": "New Task", "Status": "To Do"}')
        '{"id": "page123", "url": "...", "message": "Successfully created page"}'

    Use this tool when you need to:
    - Create a new task, project, or entry
    - Add information to a database
    - Create a record with specific properties
    """
    try:
        client = get_notion_client()

        # Remove dashes from database_id
        database_id = database_id.replace("-", "")

        # Parse the properties JSON
        properties_dict = json.loads(properties_dict_json)

        # Convert to Notion format
        notion_properties = convert_simple_properties_to_notion(
            properties_dict, database_id
        )

        # Create the page
        response = client.pages.create(
            parent={"database_id": database_id},
            properties=notion_properties
        )

        return json.dumps({
            "id": response.get("id", ""),
            "url": response.get("url", ""),
            "message": "Successfully created new page in database"
        }, ensure_ascii=False, indent=2)

    except json.JSONDecodeError as e:
        return json.dumps({
            "error": f"Invalid JSON format: {str(e)}",
            "hint": "Please provide properties as valid JSON string"
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


@tool
def update_database_item_properties(page_id: str, properties_dict_json: str) -> str:
    """
    Update properties of an existing database item (page).

    This tool modifies the properties of an existing page in a database.
    Only the properties you specify will be updated; others remain unchanged.

    Args:
        page_id: The unique ID of the page to update
        properties_dict_json: A JSON string with property names and new values.
                             Format: '{"Status": "Done", "Priority": "High"}'

    Supported property types (same as add_item_to_database):
    - Title/Name: string
    - Select: string
    - Rich Text: string
    - Number: integer or float
    - Checkbox: boolean
    - Date: "YYYY-MM-DD"
    - Multi-select: ["tag1", "tag2"]

    Returns:
        A JSON string with:
        - id: The page ID
        - url: The URL to the page
        - message: Success message

    Example:
        >>> update_database_item_properties("page123", '{"Status": "Done"}')
        '{"id": "page123", "url": "...", "message": "Successfully updated page"}'

    Use this tool when you need to:
    - Mark a task as complete
    - Change the status of a project
    - Update any property of a database entry
    """
    try:
        client = get_notion_client()

        # Remove dashes from page_id
        page_id = page_id.replace("-", "")

        # Parse the properties JSON
        properties_dict = json.loads(properties_dict_json)

        # Convert to Notion format
        notion_properties = convert_simple_properties_to_notion(properties_dict)

        # Update the page
        response = client.pages.update(
            page_id=page_id,
            properties=notion_properties
        )

        return json.dumps({
            "id": response.get("id", ""),
            "url": response.get("url", ""),
            "message": "Successfully updated page properties"
        }, ensure_ascii=False, indent=2)

    except json.JSONDecodeError as e:
        return json.dumps({
            "error": f"Invalid JSON format: {str(e)}",
            "hint": "Please provide properties as valid JSON string"
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


@tool
def append_text_to_page(page_id: str, text_content: str) -> str:
    """
    Append text content to the end of a Notion page.

    This tool adds new paragraph blocks to a page. The text will appear
    at the bottom of the page's existing content.

    Args:
        page_id: The unique ID of the page to append to
        text_content: The text to add. Can include newlines for multiple paragraphs.

    Returns:
        A JSON string with:
        - message: Success message
        - blocks_added: Number of paragraph blocks added

    Example:
        >>> append_text_to_page("page123", "This is a new note.\\n\\nAnd another paragraph.")
        '{"message": "Successfully appended content", "blocks_added": 2}'

    Use this tool when you need to:
    - Add notes to a meeting page
    - Append updates to a document
    - Add follow-up information to an existing page
    """
    try:
        client = get_notion_client()

        # Remove dashes from page_id
        page_id = page_id.replace("-", "")

        # Split content into paragraphs
        paragraphs = text_content.split("\n\n")

        # Create paragraph blocks
        blocks = []
        for para in paragraphs:
            para = para.strip()
            if para:
                blocks.append({
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [
                            {
                                "type": "text",
                                "text": {"content": para}
                            }
                        ]
                    }
                })

        if not blocks:
            return json.dumps({
                "message": "No content to append",
                "blocks_added": 0
            }, ensure_ascii=False)

        # Append blocks to the page
        client.blocks.children.append(
            block_id=page_id,
            children=blocks
        )

        return json.dumps({
            "message": "Successfully appended content to page",
            "blocks_added": len(blocks)
        }, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


# ============================================================================
# Tool Collection
# ============================================================================


def get_all_notion_tools() -> List:
    """
    Get a list of all available Notion tools for the LangChain agent.

    Returns:
        List of LangChain tool objects
    """
    return [
        search_notion,
        get_page_content,
        query_database,
        add_item_to_database,
        update_database_item_properties,
        append_text_to_page,
    ]
