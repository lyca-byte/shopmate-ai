import json
import time
from pathlib import Path
from statistics import mean
from app.rag.retriever import semantic_search_products

# CONFIGURATION
BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "rag_queries.json"
REPORT_PATH = BASE_DIR / "rag_filtered_evaluation_report.json"

TOP_K = 5

CATEGORY_MAPPING = {
    "LAP": "laptop",
    "PHN": "smartphone",
    "HPH": "headphones",
    "ACC": "accessories",
}

# DATASET LOADER
def load_evaluation_dataset():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Evaluation dataset not found: {DATASET_PATH}"
        )

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, list) or not dataset:
        raise ValueError(
            "Evaluation dataset must be a non-empty list."
        )

    return dataset

# CATEGORY DETECTION
def determine_query_category(relevant_ids):
    if not relevant_ids:
        raise ValueError(
            "Ground truth cannot be empty."
        )

    prefixes = {
        product_id.split("-")[0]
        for product_id in relevant_ids
    }

    if len(prefixes) != 1:
        raise ValueError(
            f"Ground truth contains multiple categories: {prefixes}"
        )

    prefix = next(iter(prefixes))

    if prefix not in CATEGORY_MAPPING:
        raise ValueError(
            f"Unknown product ID prefix: {prefix}"
        )

    return CATEGORY_MAPPING[prefix]

# METRIC CALCULATIONS
def calculate_metrics(retrieved_ids, relevant_ids, k=TOP_K):
    relevant_set = set(relevant_ids)
    top_results = retrieved_ids[:k]

    hits = sum(
        1 for product_id in top_results
        if product_id in relevant_set
    )

    precision = hits / k

    recall = (
        len(set(top_results) & relevant_set) / len(relevant_set)
        if relevant_set
        else 0.0
    )

    reciprocal_rank = 0.0

    for rank, product_id in enumerate(top_results, start=1):
        if product_id in relevant_set:
            reciprocal_rank = 1.0 / rank
            break

    return {
        "precision_at_k": precision,
        "recall_at_k": recall,
        "reciprocal_rank": reciprocal_rank,
        "relevant_hits": hits,
    }

# FILTERED RAG EVALUATION
def evaluate_rag_filtered():
    dataset = load_evaluation_dataset()

    evaluation_results = []
    latencies = []

    print("=" * 65)
    print("SHOPMATE AI - RAG EVALUATION WITH CATEGORY FILTERING")
    print("=" * 65)

    print(f"Total queries : {len(dataset)}")
    print(f"Top K         : {TOP_K}")
    print("-" * 65)

    for index, item in enumerate(dataset, start=1):
        query = item["query"]
        relevant_ids = item["relevant_product_ids"]

        category = determine_query_category(relevant_ids)

        print(f"\n[{index}/{len(dataset)}] Query: {query}")
        print(f"Category      : {category}")

        start_time = time.perf_counter()

        retrieved_products = semantic_search_products(
            query=query,
            match_count=TOP_K,
            filter_category=category,
        )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        latencies.append(latency_ms)

        retrieved_ids = [
            product["product_id"]
            for product in retrieved_products
        ]

        metrics = calculate_metrics(
            retrieved_ids=retrieved_ids,
            relevant_ids=relevant_ids,
            k=TOP_K,
        )

        evaluation_results.append({
            "query_id": index,
            "query": query,
            "category": category,
            "relevant_product_ids": relevant_ids,
            "retrieved_product_ids": retrieved_ids,
            "retrieved_products": [
                {
                    "product_id": product["product_id"],
                    "similarity": product["similarity"],
                }
                for product in retrieved_products
            ],
            "metrics": {
                "precision_at_5": metrics["precision_at_k"],
                "recall_at_5": metrics["recall_at_k"],
                "reciprocal_rank": metrics["reciprocal_rank"],
                "relevant_hits": metrics["relevant_hits"],
            },
            "latency_ms": round(latency_ms, 2),
        })

        print(f"Retrieved IDs : {retrieved_ids}")
        print(
            f"Precision@5   : "
            f"{metrics['precision_at_k']:.4f}"
        )
        print(
            f"Recall@5      : "
            f"{metrics['recall_at_k']:.4f}"
        )
        print(
            f"Reciprocal Rank: "
            f"{metrics['reciprocal_rank']:.4f}"
        )
        print(f"Latency       : {latency_ms:.2f} ms")

    # AGGREGATE METRICS
    average_precision = mean(
        result["metrics"]["precision_at_5"]
        for result in evaluation_results
    )

    average_recall = mean(
        result["metrics"]["recall_at_5"]
        for result in evaluation_results
    )

    mean_reciprocal_rank = mean(
        result["metrics"]["reciprocal_rank"]
        for result in evaluation_results
    )

    average_latency = mean(latencies)

    # FINAL REPORT
    report = {
        "evaluation_configuration": {
            "category_filtering": True,
            "top_k": TOP_K,
            "category_mapping": CATEGORY_MAPPING,
        },
        "evaluation_summary": {
            "total_queries": len(dataset),
            "top_k": TOP_K,
            "average_precision_at_5": average_precision,
            "average_recall_at_5": average_recall,
            "mean_reciprocal_rank": mean_reciprocal_rank,
            "average_latency_ms": average_latency,
        },
        "query_results": evaluation_results,
    }

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
        )

    # PRINT SUMMARY
    print("\n" + "=" * 65)
    print("FILTERED RAG EVALUATION SUMMARY")
    print("=" * 65)

    print(f"Total Queries      : {len(dataset)}")
    print(f"Average Precision@5: {average_precision:.4f}")
    print(f"Average Recall@5   : {average_recall:.4f}")
    print(
        f"Mean Reciprocal Rank (MRR): "
        f"{mean_reciprocal_rank:.4f}"
    )
    print(f"Average Latency    : {average_latency:.2f} ms")

    print("-" * 65)
    print(f"Report saved to: {REPORT_PATH}")
    print("=" * 65)

# ENTRY POINT
if __name__ == "__main__":
    evaluate_rag_filtered()
