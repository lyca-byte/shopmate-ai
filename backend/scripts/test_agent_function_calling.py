from app.agent.agent import generate_agent_response

def main():
    print("=" * 60)
    print("SHOPMATE AI - GEMINI FUNCTION CALLING TEST")
    print("=" * 60)

    question = (
        "Rekomendasikan laptop untuk programming "
        "dengan budget maksimal Rp20.000.000."
    )

    print("\nUSER QUESTION:")
    print(question)

    print("\nPROCESSING...")
    
    result = generate_agent_response(
        user_message=question,
        max_iterations=5,
    )

    print("\n" + "=" * 60)
    print("EXECUTED TOOLS")
    print("=" * 60)

    for index, tool in enumerate(result["tool_calls"], start=1):
        print(f"\nTool {index}: {tool['tool_name']}")
        print(f"Arguments: {tool['arguments']}")
        print(f"Success: {tool['success']}")

    print("\nTotal Tool Calls:", result["total_tool_calls"])

    print("\n" + "=" * 60)
    print("GEMINI FINAL ANSWER")
    print("=" * 60)

    print(result["answer"])

    print("\n" + "=" * 60)
    print("FUNCTION CALLING TEST COMPLETED")
    print("=" * 60)

if __name__ == "__main__":
    main()