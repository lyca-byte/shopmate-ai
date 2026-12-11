from typing import Any
from pydantic import ValidationError
from app.agent import tools

TOOL_REGISTRY = {
    "search_products": tools.search_products,
    "semantic_product_search": tools.semantic_product_search,
    "get_product_details": tools.get_product_details,
    "compare_products": tools.compare_products,
    "recommend_products": tools.recommend_products,
}

def execute_tool(
    tool_name: str,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    """
    Execute an agent tool by its registered name.
    """

    if tool_name not in TOOL_REGISTRY:
        return {
            "success": False,
            "tool_name": tool_name,
            "error": f"Unknown tool: {tool_name}",
        }

    if not isinstance(arguments, dict):
        return {
            "success": False,
            "tool_name": tool_name,
            "error": "Tool arguments must be a dictionary.",
        }

    try:
        result = TOOL_REGISTRY[tool_name](**arguments)

        return {
            "success": True,
            "tool_name": tool_name,
            "result": result,
        }

    except (ValidationError, TypeError, ValueError) as error:
        return {
            "success": False,
            "tool_name": tool_name,
            "error": str(error),
        }

    except Exception:
        return {
            "success": False,
            "tool_name": tool_name,
            "error": "Tool execution failed due to an internal error.",
        }
