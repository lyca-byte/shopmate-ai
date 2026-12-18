from typing import Any
from google.genai import types
from app.ai.llm_client import LLM_MODEL
from app.ai.prompts import SHOPMATE_SYSTEM_PROMPT
from app.agent.tool_executor import execute_tool
from app.rag.embedding import get_genai_client

# AGENT_SYSTEM_PROMPT = f"""
# {SHOPMATE_SYSTEM_PROMPT}
# Additional instructions for tool usage:
# 1. Use the available functions whenever product information must be
#    searched, retrieved, compared, or recommended.
# 2. Do not invent product information or tool execution results.
# 3. Use the tool results as the source of truth.
# 4. If a tool returns an error, explain the limitation honestly.
# 5. Do not claim that a tool was executed if it was not.
# 6. Respond in the same language as the user's question.
# 7. After receiving tool results, formulate a clear and helpful answer.
# """

AGENT_SYSTEM_PROMPT = f"""
{SHOPMATE_SYSTEM_PROMPT}
Additional instructions for tool usage:
1. Use the available functions whenever product information must be searched, retrieved, compared, or recommended.
2. Do not invent product information or tool execution results.
3. Use the tool results as the source of truth.
4. If a tool returns an error, explain the limitation honestly.
5. Do not claim that a tool was executed if it was not.
6. Respond in the same language as the user's question.
7. After receiving tool results, formulate a clear and helpful answer.

Category classification rules:
The product database supports exactly four categories:
- laptop: laptops and notebooks.
- smartphone: smartphones and mobile phones.
- headphones: headphones, headsets, earbuds, and earphones.
- accessories: computer and mobile accessories, including SSDs,
  keyboards, mice, chargers, and laptop stands.

When calling search_products, semantic_product_search, or
recommend_products, always provide the appropriate category
parameter whenever the user's query identifies a product category.

Use only these four exact category values:
- laptop
- smartphone
- headphones
- accessories

For each function, use the correct parameter name:
- search_products: category
- semantic_product_search: filter_category
- recommend_products: category

Never use a product type or subcategory as the category parameter.

Examples:
- SSD eksternal -> accessories
- Keyboard mekanikal -> accessories
- Mouse wireless -> accessories
- Charger USB-C -> accessories
- Stand laptop -> accessories
- Headphones monitoring -> headphones
- Earbuds wireless -> headphones
- Gaming headset -> headphones
- Laptop untuk programming -> laptop
- Smartphone untuk fotografi -> smartphone

If the product category is genuinely unclear, omit the category
parameter rather than guessing.
"""

# FUNCTION DECLARATIONS
FUNCTION_DECLARATIONS = [
    types.FunctionDeclaration(
        name="search_products",
        description=(
            "Search products by product name with optional "
            "category and price filters."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "query": types.Schema(
                    type=types.Type.STRING,
                    description="Product name or keyword to search."
                ),
                "category": types.Schema(
                    type=types.Type.STRING,
                    description="Optional product category."
                ),
                "min_price": types.Schema(
                    type=types.Type.INTEGER,
                    description="Optional minimum price in IDR."
                ),
                "max_price": types.Schema(
                    type=types.Type.INTEGER,
                    description="Optional maximum price in IDR."
                ),
            },
            required=["query"],
        ),
    ),

    types.FunctionDeclaration(
        name="semantic_product_search",
        description=(
            "Find products using semantic similarity based on "
            "the user's needs and product descriptions."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "query": types.Schema(
                    type=types.Type.STRING,
                    description="User's product requirements or needs."
                ),
                "match_count": types.Schema(
                    type=types.Type.INTEGER,
                    description="Number of results, between 1 and 10."
                ),
                "filter_category": types.Schema(
                    type=types.Type.STRING,
                    description="Optional category filter."
                ),
            },
            required=["query"],
        ),
    ),

    types.FunctionDeclaration(
        name="get_product_details",
        description="Retrieve complete details of a product by its ID.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "product_id": types.Schema(
                    type=types.Type.STRING,
                    description="Unique product ID, for example LAP-003."
                ),
            },
            required=["product_id"],
        ),
    ),

    types.FunctionDeclaration(
        name="compare_products",
        description=(
            "Compare two to four products using their product IDs."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "product_ids": types.Schema(
                    type=types.Type.ARRAY,
                    items=types.Schema(type=types.Type.STRING),
                    description="List of two to four product IDs."
                ),
            },
            required=["product_ids"],
        ),
    ),

    types.FunctionDeclaration(
        name="recommend_products",
        description=(
            "Recommend products based on user requirements, "
            "budget, and optional product category."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "requirements": types.Schema(
                    type=types.Type.STRING,
                    description="User's product requirements."
                ),
                "budget": types.Schema(
                    type=types.Type.INTEGER,
                    description="Optional maximum budget in IDR."
                ),
                "category": types.Schema(
                    type=types.Type.STRING,
                    description="Optional product category."
                ),
                "match_count": types.Schema(
                    type=types.Type.INTEGER,
                    description="Number of recommendations, between 1 and 10."
                ),
            },
            required=["requirements"],
        ),
    ),
]

# GEMINI TOOL CONFIGURATION
GEMINI_TOOLS = [
    types.Tool(
        function_declarations=FUNCTION_DECLARATIONS
    )
]

TOOL_CONFIG = types.ToolConfig(
    function_calling_config=types.FunctionCallingConfig(
        mode="AUTO"
    )
)

# AGENT RESPONSE GENERATOR
def generate_agent_response(
    user_message: str,
    max_iterations: int = 5,
) -> dict[str, Any]:

    if not isinstance(user_message, str) or not user_message.strip():
        raise ValueError("User message cannot be empty.")

    if max_iterations < 1:
        raise ValueError("max_iterations must be at least 1.")

    client = get_genai_client()

    contents: list[Any] = [user_message.strip()]
    executed_tools = []

    generation_config = types.GenerateContentConfig(
        system_instruction=AGENT_SYSTEM_PROMPT,
        temperature=0.2,
        max_output_tokens=1024,
        tools=GEMINI_TOOLS,
        tool_config=TOOL_CONFIG,
    )

    # Allow a limited number of tool-calling iterations.
    for iteration in range(max_iterations):

        response = client.models.generate_content(
            model=LLM_MODEL,
            contents=contents,
            config=generation_config,
        )

        if not response.candidates:
            raise RuntimeError("Gemini returned no candidates.")

        candidate = response.candidates[0]
        candidate_content = candidate.content

        if candidate_content is None:
            raise RuntimeError("Gemini returned empty candidate content.")

        function_calls = [
            part.function_call
            for part in candidate_content.parts or []
            if part.function_call is not None
        ]

        # No function call: Gemini has generated its final answer.
        if not function_calls:
            answer = response.text

            if not answer:
                raise RuntimeError("Gemini returned an empty response.")

            return {
                "answer": answer.strip(),
                "tool_calls": executed_tools,
                "total_tool_calls": len(executed_tools),
            }

        # Keep Gemini's function-call message in the conversation.
        contents.append(candidate_content)

        function_response_parts = []

        for function_call in function_calls:

            tool_name = function_call.name
            arguments = dict(function_call.args or {})

            tool_result = execute_tool(
                tool_name=tool_name,
                arguments=arguments,
            )

            executed_tools.append({
                "tool_name": tool_name,
                "arguments": arguments,
                "success": tool_result["success"],
            })

            function_response_parts.append(
                types.Part.from_function_response(
                    name=tool_name,
                    response={
                        "result": tool_result,
                    },
                )
            )

        # Send tool execution results back to Gemini.
        contents.append(
            types.Content(
                role="user",
                parts=function_response_parts,
            )
        )

    # If the iteration limit is reached, request a final answer
    # without allowing additional function calls.
    final_config = types.GenerateContentConfig(
        system_instruction=AGENT_SYSTEM_PROMPT,
        temperature=0.2,
        max_output_tokens=1024,
    )

    final_response = client.models.generate_content(
        model=LLM_MODEL,
        contents=contents,
        config=final_config,
    )

    if not final_response.text:
        raise RuntimeError("Gemini could not generate a final answer.")

    return {
        "answer": final_response.text.strip(),
        "tool_calls": executed_tools,
        "total_tool_calls": len(executed_tools),
    }