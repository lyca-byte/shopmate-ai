from app.agent.agent import generate_agent_response

TEST_SCENARIOS = [
    {
        "name": "Product Search",
        "question": "Cari laptop NovaBook dengan harga di bawah Rp20 juta.",
        "expected_tools": {"search_products"},
    },
    {
        "name": "Semantic Product Search",
        "question": (
            "Saya membutuhkan laptop untuk desain grafis "
            "dan editing video."
        ),
        "expected_tools": {
            "semantic_product_search",
            "recommend_products",
        },
    },
    {
        "name": "Product Details",
        "question": "Berikan detail lengkap produk dengan ID LAP-003.",
        "expected_tools": {"get_product_details"},
    },
    {
        "name": "Product Comparison",
        "question": "Bandingkan produk LAP-003 dan LAP-017.",
        "expected_tools": {"compare_products"},
    },
    {
        "name": "Smartphone Recommendation",
        "question": "Rekomendasikan smartphone untuk fotografi.",
        "expected_tools": {
            "recommend_products",
            "semantic_product_search",
        },
    },
]

def run_scenario(scenario, index):
    print("\n" + "=" * 60)
    print(f"TEST {index}: {scenario['name']}")
    print("=" * 60)

    print("\nUSER QUESTION:")
    print(scenario["question"])

    print("\nPROCESSING...")

    try:
        result = generate_agent_response(
            user_message=scenario["question"],
            max_iterations=5,
        )

        tool_calls = result["tool_calls"]
        answer = result["answer"]

        executed_tool_names = {
            tool["tool_name"] for tool in tool_calls
        }

        successful_tools = [
            tool for tool in tool_calls
            if tool["success"]
        ]

        expected_tools = scenario["expected_tools"]

        selection_passed = bool(
            executed_tool_names.intersection(expected_tools)
        )

        execution_passed = (
            len(tool_calls) > 0
            and len(successful_tools) == len(tool_calls)
        )

        response_passed = (
            isinstance(answer, str)
            and bool(answer.strip())
        )

        print("\nEXECUTED TOOLS:")

        if not tool_calls:
            print("No tools were executed.")

        for tool_index, tool in enumerate(tool_calls, start=1):
            print(f"\nTool {tool_index}: {tool['tool_name']}")
            print(f"Arguments: {tool['arguments']}")
            print(f"Success: {tool['success']}")

        print("\nEXPECTED TOOLS:")
        print(", ".join(sorted(expected_tools)))

        print("\nTOOL SELECTION:", "PASS" if selection_passed else "CHECK")
        print("TOOL EXECUTION:", "PASS" if execution_passed else "FAIL")
        print("RESPONSE GENERATION:", "PASS" if response_passed else "FAIL")

        print("\nGEMINI ANSWER:")
        print(answer)

        overall_passed = (
            selection_passed
            and execution_passed
            and response_passed
        )

        print("\nSCENARIO RESULT:",
              "PASS" if overall_passed else "CHECK")

        return {
            "name": scenario["name"],
            "passed": overall_passed,
            "selection": selection_passed,
            "execution": execution_passed,
            "response": response_passed,
            "total_tool_calls": len(tool_calls),
        }

    except Exception as error:
        print("\nSCENARIO ERROR:", str(error))

        return {
            "name": scenario["name"],
            "passed": False,
            "selection": False,
            "execution": False,
            "response": False,
            "total_tool_calls": 0,
        }

def main():
    print("=" * 60)
    print("SHOPMATE AI - AGENT SCENARIO TESTING")
    print("=" * 60)

    results = []

    for index, scenario in enumerate(TEST_SCENARIOS, start=1):
        result = run_scenario(scenario, index)
        results.append(result)

    print("\n" + "=" * 60)
    print("FINAL TEST SUMMARY")
    print("=" * 60)

    for result in results:
        status = "PASS" if result["passed"] else "CHECK"

        print(
            f"{result['name']}: {status} "
            f"| Tool Calls: {result['total_tool_calls']}"
        )

    total_passed = sum(
        1 for result in results if result["passed"]
    )

    print("\nTOTAL SCENARIOS:", len(results))
    print("PASSED:", total_passed)
    print("NEED REVIEW:", len(results) - total_passed)

    print("\n" + "=" * 60)
    print("AGENT SCENARIO TESTING COMPLETED")
    print("=" * 60)

if __name__ == "__main__":
    main()