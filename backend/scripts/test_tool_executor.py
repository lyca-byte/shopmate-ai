from app.agent.tool_executor import execute_tool

def main():
    print("=" * 60)
    print("SHOPMATE AI - TOOL EXECUTOR TEST")
    print("=" * 60)

    # Test 1: Valid tool
    print("\nTEST 1: Valid Tool")

    result = execute_tool(
        tool_name="get_product_details",
        arguments={"product_id": "LAP-003"},
    )

    print(f"Success: {result['success']}")

    if result["success"]:
        product = result["result"]
        print(f"Product: {product['name']}")
        print(f"Price: Rp {product['price']:,}")

    # Test 2: Unknown tool
    print("\nTEST 2: Unknown Tool")

    result = execute_tool(
        tool_name="delete_all_products",
        arguments={},
    )

    print(f"Success: {result['success']}")
    print(f"Error: {result['error']}")

    # Test 3: Invalid arguments
    print("\nTEST 3: Invalid Arguments")

    result = execute_tool(
        tool_name="get_product_details",
        arguments={},
    )

    print(f"Success: {result['success']}")
    print(f"Error: {result['error']}")

    # Test 4: Invalid argument type
    print("\nTEST 4: Invalid Argument Type")

    result = execute_tool(
        tool_name="search_products",
        arguments=["laptop"],
    )

    print(f"Success: {result['success']}")
    print(f"Error: {result['error']}")

    print("\n" + "=" * 60)
    print("TOOL EXECUTOR TEST COMPLETED")
    print("=" * 60)

if __name__ == "__main__":
    main()
