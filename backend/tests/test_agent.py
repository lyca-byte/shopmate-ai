from unittest.mock import MagicMock, patch
import pytest
from google.genai import types
from app.agent.agent import (
    generate_agent_response,
    FUNCTION_DECLARATIONS,
    GEMINI_TOOLS,
)

# HELPERS
def create_text_response(text):
    return types.GenerateContentResponse(
        candidates=[
            types.Candidate(
                content=types.Content(
                    role="model",
                    parts=[types.Part.from_text(text=text)],
                ),
                finish_reason=types.FinishReason.STOP,
            )
        ]
    )

def create_function_call_response(name, arguments):
    return types.GenerateContentResponse(
        candidates=[
            types.Candidate(
                content=types.Content(
                    role="model",
                    parts=[
                        types.Part.from_function_call(
                            name=name,
                            args=arguments,
                        )
                    ],
                ),
                finish_reason=types.FinishReason.STOP,
            )
        ]
    )

# INPUT VALIDATION
@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_empty_message(mock_client):
    with pytest.raises(ValueError, match="User message cannot be empty"):
        generate_agent_response("")

    mock_client.assert_not_called()

@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_whitespace_message(mock_client):
    with pytest.raises(ValueError, match="User message cannot be empty"):
        generate_agent_response("   ")

    mock_client.assert_not_called()

@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_invalid_message_type(mock_client):
    with pytest.raises(ValueError, match="User message cannot be empty"):
        generate_agent_response(None)

    mock_client.assert_not_called()

@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_invalid_max_iterations(mock_client):
    with pytest.raises(ValueError, match="max_iterations must be at least 1"):
        generate_agent_response(
            "Cari laptop",
            max_iterations=0,
        )

    mock_client.assert_not_called()

# GEMINI RESPONSE VALIDATION
@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_no_candidates(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.models.generate_content.return_value = (
        types.GenerateContentResponse(candidates=[])
    )

    with pytest.raises(RuntimeError, match="Gemini returned no candidates"):
        generate_agent_response("Cari laptop")

@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_empty_candidate_content(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    response = types.GenerateContentResponse(
        candidates=[
            types.Candidate(
                content=None,
                finish_reason=types.FinishReason.STOP,
            )
        ]
    )

    mock_client.models.generate_content.return_value = response

    with pytest.raises(
        RuntimeError,
        match="Gemini returned empty candidate content",
    ):
        generate_agent_response("Cari laptop")

@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_empty_text(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.models.generate_content.return_value = (
        create_text_response("")
    )

    with pytest.raises(RuntimeError, match="Gemini returned an empty response"):
        generate_agent_response("Cari laptop")

# NORMAL TEXT RESPONSE
@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_success(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.models.generate_content.return_value = (
        create_text_response("  Berikut rekomendasi laptop.  ")
    )

    result = generate_agent_response("Cari laptop")

    assert result == {
        "answer": "Berikut rekomendasi laptop.",
        "tool_calls": [],
        "total_tool_calls": 0,
    }

    mock_client.models.generate_content.assert_called_once()

# TOOL CALL EXECUTION
@patch("app.agent.agent.execute_tool")
@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_with_tool_call(
    mock_get_client,
    mock_execute_tool,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_execute_tool.return_value = {
        "success": True,
        "tool_name": "search_products",
        "result": [
            {"id": "LAP-001", "name": "NovaBook Pro 14"}
        ],
    }

    mock_client.models.generate_content.side_effect = [
        create_function_call_response(
            "search_products",
            {"query": "NovaBook"},
        ),
        create_text_response(
            "Saya menemukan NovaBook Pro 14."
        ),
    ]

    result = generate_agent_response("Cari NovaBook")

    assert result["answer"] == "Saya menemukan NovaBook Pro 14."
    assert result["total_tool_calls"] == 1

    assert result["tool_calls"] == [
        {
            "tool_name": "search_products",
            "arguments": {"query": "NovaBook"},
            "success": True,
        }
    ]

    mock_execute_tool.assert_called_once_with(
        tool_name="search_products",
        arguments={"query": "NovaBook"},
    )

    assert mock_client.models.generate_content.call_count == 2

@patch("app.agent.agent.execute_tool")
@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_tool_failure(
    mock_get_client,
    mock_execute_tool,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_execute_tool.return_value = {
        "success": False,
        "tool_name": "search_products",
        "error": "Tool execution failed.",
    }

    mock_client.models.generate_content.side_effect = [
        create_function_call_response(
            "search_products",
            {"query": "UnknownProduct"},
        ),
        create_text_response(
            "Maaf, pencarian produk mengalami kendala."
        ),
    ]

    result = generate_agent_response("Cari produk")

    assert result["total_tool_calls"] == 1
    assert result["tool_calls"][0]["success"] is False

    assert result["answer"] == (
        "Maaf, pencarian produk mengalami kendala."
    )

# ITERATION LIMIT
@patch("app.agent.agent.execute_tool")
@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_max_iterations(
    mock_get_client,
    mock_execute_tool,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_execute_tool.return_value = {
        "success": True,
        "tool_name": "search_products",
        "result": [],
    }

    mock_client.models.generate_content.side_effect = [
        create_function_call_response(
            "search_products",
            {"query": "NovaBook"},
        ),
        create_text_response(
            "Berikut hasil pencarian terakhir."
        ),
    ]

    result = generate_agent_response(
        "Cari NovaBook",
        max_iterations=1,
    )

    assert result["answer"] == "Berikut hasil pencarian terakhir."
    assert result["total_tool_calls"] == 1

    assert mock_client.models.generate_content.call_count == 2

    # Final request must not enable additional tools.
    final_call = mock_client.models.generate_content.call_args

    assert final_call.kwargs["config"].tools is None

@patch("app.agent.agent.execute_tool")
@patch("app.agent.agent.get_genai_client")
def test_generate_agent_response_empty_final_response(
    mock_get_client,
    mock_execute_tool,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_execute_tool.return_value = {
        "success": True,
        "tool_name": "search_products",
        "result": [],
    }

    mock_client.models.generate_content.side_effect = [
        create_function_call_response(
            "search_products",
            {"query": "NovaBook"},
        ),
        create_text_response(""),
    ]

    with pytest.raises(
        RuntimeError,
        match="Gemini could not generate a final answer",
    ):
        generate_agent_response(
            "Cari NovaBook",
            max_iterations=1,
        )

# FUNCTION DECLARATIONS
def test_agent_function_declarations():
    expected_tools = {
        "search_products",
        "semantic_product_search",
        "get_product_details",
        "compare_products",
        "recommend_products",
    }

    actual_tools = {
        declaration.name
        for declaration in FUNCTION_DECLARATIONS
    }

    assert actual_tools == expected_tools
    assert len(GEMINI_TOOLS) == 1