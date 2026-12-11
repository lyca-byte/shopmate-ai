from app.agent.tools import normalize_category

def main():
    test_cases = {
        "Laptops": "laptop",
        "laptop": "laptop",
        "Smartphones": "smartphone",
        "Headphones": "headphones",
        "Accessories": "accessories",
        None: None,
    }

    print("=" * 50)
    print("CATEGORY NORMALIZATION TEST")
    print("=" * 50)

    for original, expected in test_cases.items():
        result = normalize_category(original)

        print(
            f"Input: {original!r} | "
            f"Result: {result!r} | "
            f"Expected: {expected!r} | "
            f"Passed: {result == expected}"
        )

        assert result == expected

    print("\nAll category normalization tests passed.")

if __name__ == "__main__":
    main()
