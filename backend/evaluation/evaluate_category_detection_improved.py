import json
import time
import sys
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from google.genai import types
from app.agent.agent import (
    AGENT_SYSTEM_PROMPT,
    GEMINI_TOOLS,
    LLM_MODEL,
    TOOL_CONFIG,
    get_genai_client,
)

# CONFIGURATION
DATASET_PATH = BASE_DIR / "rag_queries.json"
REPORT_PATH = BASE_DIR / "category_detection_improved_report.json"
CATEGORY_MAPPING = {
    "LAP": "laptop",
    "PHN": "smartphone",
    "HPH": "headphones",
    "ACC": "accessories",
}
VALID_CATEGORIES = set(CATEGORY_MAPPING.values())
CATEGORY_ARGUMENTS = {
    "search_products": "category",
    "semantic_product_search": "filter_category",
    "recommend_products": "category",
}
CHECKPOINT_PATH = (
    BASE_DIR / "category_detection_improved_checkpoint.json"
)
MAX_RETRIES = 4
RETRY_DELAY_SECONDS = 5

# IMPROVED CATEGORY INSTRUCTIONS
IMPROVED_CATEGORY_INSTRUCTIONS = """
Additional category classification rules:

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
laptop, smartphone, headphones, accessories.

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

IMPROVED_AGENT_SYSTEM_PROMPT = (
    AGENT_SYSTEM_PROMPT
    + "\\n\\n"
    + IMPROVED_CATEGORY_INSTRUCTIONS
)

# DATASET
def load_dataset():
    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, list) or not dataset:
        raise ValueError("Dataset must be a non-empty list.")

    for index, item in enumerate(dataset):
        if "query" not in item or "relevant_product_ids" not in item:
            raise ValueError(
                f"Invalid dataset structure at index {index}."
            )

        relevant_ids = item["relevant_product_ids"]

        if not relevant_ids:
            raise ValueError(
                f"Empty ground truth at index {index}."
            )

        prefixes = {
            product_id.split("-")[0]
            for product_id in relevant_ids
        }

        if len(prefixes) != 1:
            raise ValueError(
                f"Multiple product categories at index {index}: "
                f"{prefixes}"
            )

        prefix = next(iter(prefixes))

        if prefix not in CATEGORY_MAPPING:
            raise ValueError(
                f"Unknown product prefix at index {index}: {prefix}"
            )

        item["expected_category"] = CATEGORY_MAPPING[prefix]

    return dataset

# CATEGORY NORMALIZATION
def normalize_category(category):
    if not isinstance(category, str):
        return None

    normalized = category.strip().lower()

    aliases = {
        "laptops": "laptop",
        "smartphones": "smartphone",
        "headphone": "headphones",
        "accessory": "accessories",
    }

    normalized = aliases.get(normalized, normalized)

    if normalized not in VALID_CATEGORIES:
        return None

    return normalized

# GEMINI CATEGORY DETECTION
def generate_content_with_retry(client, query, config):
    for attempt in range(MAX_RETRIES):
        try:
            return client.models.generate_content(
                model=LLM_MODEL,
                contents=query,
                config=config,
            )

        except Exception as error:
            is_last_attempt = attempt == MAX_RETRIES - 1

            if is_last_attempt:
                raise

            delay = RETRY_DELAY_SECONDS * (2 ** attempt)

            print(
                f"  API error: {error}"
            )
            print(
                f"  Retrying in {delay} seconds "
                f"({attempt + 1}/{MAX_RETRIES})..."
            )

            time.sleep(delay)

def detect_category(client, query):
    config = types.GenerateContentConfig(
        system_instruction=IMPROVED_AGENT_SYSTEM_PROMPT,
        temperature=0.2,
        max_output_tokens=1024,
        tools=GEMINI_TOOLS,
        tool_config=TOOL_CONFIG,
    )

    response = generate_content_with_retry(
        client=client,
        query=query,
        config=config,
    )

    empty_result = {
        "tool_name": None,
        "arguments": {},
        "raw_category": None,
        "predicted_category": None,
    }

    if not response.candidates:
        return empty_result

    candidate = response.candidates[0]
    content = candidate.content

    if not content or not content.parts:
        return empty_result

    first_function_call = None

    for part in content.parts:
        function_call = part.function_call

        if not function_call:
            continue

        tool_name = function_call.name
        arguments = dict(function_call.args or {})

        if first_function_call is None:
            first_function_call = {
                "tool_name": tool_name,
                "arguments": arguments,
            }

        category_argument = CATEGORY_ARGUMENTS.get(tool_name)

        if category_argument is None:
            continue

        raw_category = arguments.get(category_argument)

        return {
            "tool_name": tool_name,
            "arguments": arguments,
            "raw_category": raw_category,
            "predicted_category": normalize_category(raw_category),
        }

    if first_function_call is not None:
        return {
            **first_function_call,
            "raw_category": None,
            "predicted_category": None,
        }

    return empty_result

# CHECKPOINT
def load_checkpoint():
    if not CHECKPOINT_PATH.exists():
        return []

    with CHECKPOINT_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_checkpoint(results):
    with CHECKPOINT_PATH.open("w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False,
        )

# EVALUATION
def evaluate_category_detection(dataset):
    client = get_genai_client()

    results = load_checkpoint()

    completed_queries = {
        result["query"]
        for result in results
    }

    print(f"Previously completed: {len(results)} queries")
    print()

    for index, item in enumerate(dataset, start=1):
        query = item["query"]

        if query in completed_queries:
            print(f"[{index}/{len(dataset)}] Skipped: {query}")
            continue

        expected = item["expected_category"]

        print(f"[{index}/{len(dataset)}] {query}")

        start_time = time.perf_counter()

        try:
            detection = detect_category(
                client=client,
                query=query,
            )

            latency_ms = (
                time.perf_counter() - start_time
            ) * 1000

            predicted = detection["predicted_category"]

            is_correct = predicted == expected
            is_detected = predicted is not None

            result = {
                "query": query,
                "expected_category": expected,
                "predicted_category": predicted,
                "raw_category": detection["raw_category"],
                "tool_name": detection["tool_name"],
                "tool_arguments": detection["arguments"],
                "is_detected": is_detected,
                "is_correct": is_correct,
                "latency_ms": round(latency_ms, 2),
                "error": None,
            }

        except Exception as error:
            latency_ms = (
                time.perf_counter() - start_time
            ) * 1000

            print(f"  Failed: {error}")

            result = {
                "query": query,
                "expected_category": expected,
                "predicted_category": None,
                "raw_category": None,
                "tool_name": None,
                "tool_arguments": {},
                "is_detected": False,
                "is_correct": False,
                "latency_ms": round(latency_ms, 2),
                "error": str(error),
            }

        results.append(result)
        save_checkpoint(results)

        completed_queries.add(query)

        print(
            f"  Expected: {expected} | "
            f"Predicted: {result['predicted_category'] or 'Not detected'} | "
            f"Correct: {result['is_correct']}"
        )

    return results

# METRICS
def calculate_metrics(results):
    total_queries = len(results)

    correct_predictions = sum(
        result["is_correct"]
        for result in results
    )

    detected_queries = sum(
        result["is_detected"]
        for result in results
    )

    accuracy = correct_predictions / total_queries

    detection_rate = detected_queries / total_queries

    average_latency = sum(
        result["latency_ms"]
        for result in results
    ) / total_queries

    per_category = {}

    for category in sorted(VALID_CATEGORIES):
        category_results = [
            result
            for result in results
            if result["expected_category"] == category
        ]

        if not category_results:
            continue

        correct = sum(
            result["is_correct"]
            for result in category_results
        )

        per_category[category] = {
            "total": len(category_results),
            "correct": correct,
            "accuracy": round(correct / len(category_results), 4),
        }

    confusion_matrix = defaultdict(lambda: defaultdict(int))

    for result in results:
        expected = result["expected_category"]
        predicted = result["predicted_category"] or "undetected"

        confusion_matrix[expected][predicted] += 1

    return {
        "total_queries": total_queries,
        "correct_predictions": correct_predictions,
        "detected_queries": detected_queries,
        "accuracy": round(accuracy, 4),
        "detection_rate": round(detection_rate, 4),
        "average_latency_ms": round(average_latency, 2),
        "per_category_accuracy": per_category,
        "confusion_matrix": {
            category: dict(predictions)
            for category, predictions in confusion_matrix.items()
        },
    }

# MAIN
def main():
    dataset = load_dataset()

    print("=" * 60)
    print("CATEGORY DETECTION BASELINE EVALUATION")
    print("=" * 60)
    print(f"Total queries: {len(dataset)}")
    print()

    results = evaluate_category_detection(dataset)
    metrics = calculate_metrics(results)

    report = {
        "experiment": "Category Detection Baseline",
        "description": (
            "Category detection using the existing Agent system prompt "
            "and Gemini function declarations."
        ),
        "model": LLM_MODEL,
        "total_queries": len(dataset),
        "metrics": metrics,
        "results": results,
    }

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
        )

    print()
    print("=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)

    print(f"Accuracy: {metrics['accuracy']:.2%}")
    print(f"Detection Rate: {metrics['detection_rate']:.2%}")
    print(
        f"Average Latency: "
        f"{metrics['average_latency_ms']:.2f} ms"
    )

    print("\nPer-category Accuracy:")

    for category, values in metrics["per_category_accuracy"].items():
        print(
            f"  {category}: "
            f"{values['correct']}/{values['total']} "
            f"({values['accuracy']:.2%})"
        )

    print("\nConfusion Matrix:")

    print(
        json.dumps(
            metrics["confusion_matrix"],
            indent=4,
            ensure_ascii=False,
        )
    )

    print(f"\nReport saved to: {REPORT_PATH}")

if __name__ == "__main__":
    main()
