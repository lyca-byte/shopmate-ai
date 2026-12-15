
import json
import re
import time
from pathlib import Path
from statistics import mean
from typing import Any

from app.agent.agent import generate_agent_response
from app.core.supabase import get_supabase_client


# CONFIGURATION

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "agent_queries.json"
REPORT_PATH = BASE_DIR / "agent_evaluation_report.json"

MAX_RETRIES = 2
RETRY_DELAY_SECONDS = 2

PRODUCT_ID_PATTERN = re.compile(
    r"\b(?:LAP|PHN|HPH|ACC)-\d{3}\b",
    re.IGNORECASE,
)

PRICE_PATTERN = re.compile(
    r"Rp\s*((?:\d{1,3}(?:[.,]\d{3})+|\d+))(?!\s*(?:juta|jt|ribu))",
    re.IGNORECASE,
)


# DATA LOADERS

def load_dataset() -> list[dict[str, Any]]:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, list) or not dataset:
        raise ValueError("Dataset must be a non-empty list.")

    return dataset


def load_product_catalog() -> dict[str, dict[str, Any]]:
    supabase = get_supabase_client()

    response = (
        supabase.table("products")
        .select("id, name, price, specifications")
        .execute()
    )

    products = response.data or []

    return {
        product["id"]: product
        for product in products
    }


# HELPER FUNCTIONS

def normalize_category(value: Any) -> str | None:
    if not isinstance(value, str):
        return None

    aliases = {
        "laptops": "laptop",
        "smartphones": "smartphone",
        "headphone": "headphones",
        "accessory": "accessories",
    }

    normalized = value.strip().lower()

    return aliases.get(normalized, normalized)


def is_retryable_error(error: Exception) -> bool:
    error_message = str(error).lower()

    retryable_patterns = [
        "503",
        "502",
        "504",
        "429",
        "unavailable",
        "resource_exhausted",
        "deadline_exceeded",
        "server disconnected",
        "connection reset",
        "connection aborted",
        "timed out",
        "timeout",
        "temporarily unavailable",
    ]

    return any(
        pattern in error_message
        for pattern in retryable_patterns
    )


def extract_product_ids(text: str) -> list[str]:
    return list({
        product_id.upper()
        for product_id in PRODUCT_ID_PATTERN.findall(text or "")
    })


def extract_price_claims(text: str) -> list[int]:
    claims = []

    pattern = re.compile(
        r"Rp\s*([\d.,]+)",
        re.IGNORECASE,
    )

    for match in pattern.finditer(text or ""):
        remaining_text = (text or "")[match.end():]

        # Ignore budget expressions such as Rp15 juta or Rp20 jt.
        if re.match(
            r"\s*(?:juta|jt|ribu)\b",
            remaining_text,
            re.IGNORECASE,
        ):
            continue

        digits = re.sub(r"\D", "", match.group(1))

        if digits:
            claims.append(int(digits))

    return claims


def validate_tool_arguments(
    expected_tool: str,
    arguments: dict[str, Any],
    constraints: dict[str, Any],
) -> bool:

    if expected_tool == "search_products":
        query = str(arguments.get("query", "")).lower()

        max_price = constraints.get("max_price")

        query_valid = "aerobook" in query

        budget_valid = (
            max_price is None
            or (
                isinstance(arguments.get("max_price"), int)
                and arguments["max_price"] <= max_price
            )
        )

        return query_valid and budget_valid

    if expected_tool == "semantic_product_search":
        category = normalize_category(
            arguments.get("filter_category")
        )

        return category == constraints.get("category")

    if expected_tool == "get_product_details":
        expected_ids = constraints.get("product_ids", [])

        return (
            arguments.get("product_id") in expected_ids
        )

    if expected_tool == "compare_products":
        expected_ids = set(
            constraints.get("product_ids", [])
        )

        actual_ids = set(
            arguments.get("product_ids", [])
        )

        return actual_ids == expected_ids

    if expected_tool == "recommend_products":
        category = normalize_category(
            arguments.get("category")
        )

        max_budget = constraints.get("max_price")
        actual_budget = arguments.get("budget")

        budget_valid = (
            max_budget is None
            or (
                isinstance(actual_budget, int)
                and actual_budget <= max_budget
            )
        )

        return (
            category == constraints.get("category")
            and budget_valid
        )

    return False


# GROUNDEDNESS CHECKS

def evaluate_groundedness(
    answer: str,
    tool_calls: list[dict[str, Any]],
    constraints: dict[str, Any],
    product_catalog: dict[str, dict[str, Any]],
) -> dict[str, Any]:

    answer_ids = extract_product_ids(answer)

    argument_ids = []

    for call in tool_calls:
        arguments = call.get("arguments", {})

        if arguments.get("product_id"):
            argument_ids.append(
                arguments["product_id"].upper()
            )

        argument_ids.extend(
            product_id.upper()
            for product_id in arguments.get("product_ids", [])
        )

    # Identify products using both IDs and product names.
    referenced_ids = set(answer_ids + argument_ids)

    normalized_answer = re.sub(
        r"\s+",
        " ",
        answer.lower(),
    )

    for product_id, product in product_catalog.items():
        product_name = re.sub(
            r"\s+",
            " ",
            product.get("name", "").strip().lower(),
        )

        if product_name and product_name in normalized_answer:
            referenced_ids.add(product_id)

    invalid_ids = [
        product_id
        for product_id in referenced_ids
        if product_id not in product_catalog
    ]

    mentioned_products = [
        product_catalog[product_id]
        for product_id in referenced_ids
        if product_id in product_catalog
    ]

    # Extract explicit product price claims.
    price_claims = extract_price_claims(answer)

    max_budget = constraints.get("max_price")

    # Do not evaluate the stated maximum budget as a product price.
    product_price_claims = [
        price
        for price in price_claims
        if price != max_budget
    ]

    known_product_prices = {
        product.get("price")
        for product in mentioned_products
    }

    price_checks = []

    for claimed_price in product_price_claims:
        matched = claimed_price in known_product_prices

        price_checks.append({
            "claimed_price": claimed_price,
            "matches_product_data": matched,
        })

    # Check budget compliance for all identified products.
    budget_violations = []

    if max_budget is not None:
        for product_id in referenced_ids:
            product = product_catalog.get(product_id)

            if product and product["price"] > max_budget:
                budget_violations.append({
                    "product_id": product_id,
                    "price": product["price"],
                    "maximum_budget": max_budget,
                })

    checks = {
        "answer_non_empty": bool(answer and answer.strip()),
        "product_ids_valid": not invalid_ids,
        "price_claims_valid": all(
            item["matches_product_data"]
            for item in price_checks
        ),
        "budget_compliant": not budget_violations,
    }

    return {
        "checks": checks,
        "invalid_product_ids": invalid_ids,
        "price_claims": price_checks,
        "budget_violations": budget_violations,
        "referenced_product_ids": sorted(referenced_ids),
        "groundedness_passed": all(checks.values()),
    }


# AGENT EVALUATION

def evaluate_agent():
    dataset = load_dataset()

    print("=" * 65)
    print("SHOPMATE AI - AGENT EVALUATION")
    print("=" * 65)

    print(f"Total scenarios : {len(dataset)}")
    print("-" * 65)

    # Load ground-truth product data once.
    product_catalog = load_product_catalog()

    if not product_catalog:
        raise RuntimeError("Product catalog is empty.")

    print(f"Products loaded : {len(product_catalog)}")
    print("-" * 65)

    evaluation_results = []
    latencies = []

    for index, item in enumerate(dataset, start=1):
        scenario_id = item["scenario_id"]
        query = item["query"]
        expected_tool = item["expected_tool"]
        constraints = item["expected_constraints"]

        print(f"\n[{index}/{len(dataset)}] {scenario_id}")
        print(f"Query         : {query}")
        print(f"Expected tool : {expected_tool}")

        start_time = time.perf_counter()

        agent_result = None
        execution_error = None
        attempt_count = 0

        # Retry temporary errors up to MAX_RETRIES times.
        for attempt in range(1, MAX_RETRIES + 2):
            attempt_count = attempt

            try:
                agent_result = generate_agent_response(
                    user_message=query
                )

                execution_error = None
                break

            except Exception as error:
                execution_error = str(error)

                if (
                    attempt > MAX_RETRIES
                    or not is_retryable_error(error)
                ):
                    break

                print(
                    f"Retry {attempt}/{MAX_RETRIES} "
                    f"after temporary error: {error}"
                )

                time.sleep(
                    RETRY_DELAY_SECONDS * attempt
                )

        if agent_result is None:
            agent_result = {
                "answer": "",
                "tool_calls": [],
                "total_tool_calls": 0,
            }

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        latencies.append(latency_ms)

        answer = agent_result["answer"]
        tool_calls = agent_result["tool_calls"]

        called_tool_names = [
            call["tool_name"]
            for call in tool_calls
        ]

        expected_calls = [
            call
            for call in tool_calls
            if call["tool_name"] == expected_tool
        ]

        # TOOL SELECTION
        tool_selected = len(expected_calls) > 0

        # TOOL EXECUTION
        tool_execution_success = (
            tool_selected
            and any(
                call["success"]
                for call in expected_calls
            )
        )

        # TOOL ARGUMENT VALIDATION
        argument_checks = [
            validate_tool_arguments(
                expected_tool=expected_tool,
                arguments=call.get("arguments", {}),
                constraints=constraints,
            )
            for call in expected_calls
        ]

        arguments_valid = (
            any(argument_checks)
            if argument_checks
            else False
        )

        # GROUNDEDNESS
        groundedness = evaluate_groundedness(
            answer=answer,
            tool_calls=tool_calls,
            constraints=constraints,
            product_catalog=product_catalog,
        )

        result = {
            "scenario_id": scenario_id,
            "attempt_count": attempt_count,
            "query": query,
            "expected_tool": expected_tool,
            "called_tools": called_tool_names,
            "tool_selected_correctly": tool_selected,
            "tool_execution_success": tool_execution_success,
            "tool_arguments_valid": arguments_valid,
            "tool_calls": tool_calls,
            "total_tool_calls": agent_result["total_tool_calls"],
            "answer": answer,
            "groundedness": groundedness,
            "latency_ms": round(latency_ms, 2),
            "execution_error": execution_error,
        }

        evaluation_results.append(result)

        print(f"Called tools  : {called_tool_names}")
        print(f"Tool selected : {tool_selected}")
        print(f"Execution OK  : {tool_execution_success}")
        print(f"Arguments OK  : {arguments_valid}")
        print(
            f"Groundedness  : "
            f"{groundedness['groundedness_passed']}"
        )
        print(f"Tool calls    : {agent_result['total_tool_calls']}")
        print(f"Latency       : {latency_ms:.2f} ms")
        print(f"Attempts      : {attempt_count}")

        if execution_error:
            print(f"Error         : {execution_error}")

    # AGGREGATE METRICS

    total_scenarios = len(evaluation_results)

    tool_selection_accuracy = mean(
        result["tool_selected_correctly"]
        for result in evaluation_results
    )

    execution_success_rate = mean(
        result["tool_execution_success"]
        for result in evaluation_results
    )

    argument_accuracy = mean(
        result["tool_arguments_valid"]
        for result in evaluation_results
    )

    groundedness_rate = mean(
        result["groundedness"]["groundedness_passed"]
        for result in evaluation_results
    )

    average_tool_calls = mean(
        result["total_tool_calls"]
        for result in evaluation_results
    )

    average_latency = mean(latencies)

    report = {
        "evaluation_summary": {
            "total_scenarios": total_scenarios,
            "product_catalog_size": len(product_catalog),
            "tool_selection_accuracy": tool_selection_accuracy,
            "tool_execution_success_rate": execution_success_rate,
            "tool_argument_accuracy": argument_accuracy,
            "groundedness_pass_rate": groundedness_rate,
            "average_tool_calls": average_tool_calls,
            "average_latency_ms": average_latency,
        },
        "scenario_results": evaluation_results,
        "evaluation_notes": [
            "Tool selection is evaluated against the expected tool.",
            "Tool execution success uses the agent's recorded success flag.",
            "Groundedness checks product IDs, explicit Rp price claims, and budget compliance for product IDs mentioned in the answer.",
            "Product information not explicitly stated in the answer is not automatically verified.",
            "Tool execution results are not exposed in the agent response, so this report does not verify every retrieved product.",
            "Temporary API and connection errors are retried up to two times.",
            "Attempt count includes the initial execution and all retries.",
        ],
    }

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
        )

    # FINAL SUMMARY

    print("\n" + "=" * 65)
    print("AGENT EVALUATION SUMMARY")
    print("=" * 65)

    print(f"Total Scenarios              : {total_scenarios}")
    print(
        f"Tool Selection Accuracy     : "
        f"{tool_selection_accuracy:.4f}"
    )
    print(
        f"Tool Execution Success Rate : "
        f"{execution_success_rate:.4f}"
    )
    print(
        f"Tool Argument Accuracy      : "
        f"{argument_accuracy:.4f}"
    )
    print(
        f"Groundedness Pass Rate      : "
        f"{groundedness_rate:.4f}"
    )
    print(
        f"Average Tool Calls          : "
        f"{average_tool_calls:.2f}"
    )
    print(
        f"Average Latency             : "
        f"{average_latency:.2f} ms"
    )

    print("-" * 65)
    print(f"Report saved to: {REPORT_PATH}")
    print("=" * 65)


if __name__ == "__main__":
    evaluate_agent()
