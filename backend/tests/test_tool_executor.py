from unittest.mock import patch
import pytest
from pydantic import ValidationError
from app.agent.tool_executor import execute_tool

@patch("app.agent.tool_executor.TOOL_REGISTRY")
def test_execute_tool_success(mock_registry):
    mock_registry.__contains__.return_value = True
    mock_registry.__getitem__.return_value = lambda query: [
        {"id": "LAP-001", "name": "NovaBook Pro 14"}
    ]

    result = execute_tool(
        tool_name="search_products",
        arguments={"query": "NovaBook"}
    )

    assert result == {
        "success": True,
        "tool_name": "search_products",
        "result": [
            {"id": "LAP-001", "name": "NovaBook Pro 14"}
        ]
    }

def test_execute_tool_unknown_name():
    result = execute_tool(
        tool_name="unknown_tool",
        arguments={}
    )

    assert result == {
        "success": False,
        "tool_name": "unknown_tool",
        "error": "Unknown tool: unknown_tool"
    }

@pytest.mark.parametrize(
    "arguments",
    [
        None,
        [],
        "invalid",
        123
    ]
)
def test_execute_tool_invalid_arguments_type(arguments):
    result = execute_tool(
        tool_name="search_products",
        arguments=arguments
    )

    assert result["success"] is False
    assert result["tool_name"] == "search_products"
    assert result["error"] == "Tool arguments must be a dictionary."

@patch("app.agent.tool_executor.TOOL_REGISTRY")
def test_execute_tool_validation_error(mock_registry):
    mock_registry.__contains__.return_value = True

    validation_error = ValidationError.from_exception_data(
        "SearchProductsInput",
        [
            {
                "type": "missing",
                "loc": ("query",),
                "input": {}
            }
        ]
    )

    mock_registry.__getitem__.side_effect = validation_error

    result = execute_tool(
        tool_name="search_products",
        arguments={"query": "NovaBook"}
    )

    assert result["success"] is False
    assert result["tool_name"] == "search_products"
    assert "validation error" in result["error"].lower()

@patch("app.agent.tool_executor.TOOL_REGISTRY")
def test_execute_tool_type_error(mock_registry):
    mock_registry.__contains__.return_value = True

    def raise_type_error(**kwargs):
        raise TypeError("Unexpected argument")

    mock_registry.__getitem__.return_value = raise_type_error

    result = execute_tool(
        tool_name="search_products",
        arguments={"invalid": "argument"}
    )

    assert result["success"] is False
    assert result["tool_name"] == "search_products"
    assert "Unexpected argument" in result["error"]

@patch("app.agent.tool_executor.TOOL_REGISTRY")
def test_execute_tool_value_error(mock_registry):
    mock_registry.__contains__.return_value = True

    def raise_value_error(**kwargs):
        raise ValueError("Invalid product query")

    mock_registry.__getitem__.return_value = raise_value_error

    result = execute_tool(
        tool_name="search_products",
        arguments={"query": ""}
    )

    assert result["success"] is False
    assert result["tool_name"] == "search_products"
    assert "Invalid product query" in result["error"]

@patch("app.agent.tool_executor.TOOL_REGISTRY")
def test_execute_tool_internal_error(mock_registry):
    mock_registry.__contains__.return_value = True

    def raise_internal_error(**kwargs):
        raise RuntimeError("Database connection details")

    mock_registry.__getitem__.return_value = raise_internal_error

    result = execute_tool(
        tool_name="search_products",
        arguments={"query": "NovaBook"}
    )

    assert result == {
        "success": False,
        "tool_name": "search_products",
        "error": "Tool execution failed due to an internal error."
    }