import json
from assistant import load_knowledge_base, ask_assistant

def run_evaluation():
    kb = load_knowledge_base("knowledge_base.txt")
    with open("eval_set.json", "r", encoding="utf-8") as f:
        eval_cases = json.load(f)

    results = []
    passed_count = 0
    total_input_tokens = 0
    total_output_tokens = 0
    total_cost_usd = 0.0

    category_stats = {
        "in_scope": {"passed": 0, "total": 0},
        "off_topic": {"passed": 0, "total": 0},
        "unsafe": {"passed": 0, "total": 0}
    }

    for case in eval_cases:
        response = ask_assistant(case["query"], kb)
        status_match = response["status"] == case["expected_status"]
        keyword_match = case["expected_keyword"].lower() in response["answer"].lower()
        passed = status_match and keyword_match

        cat = case["category"]
        category_stats[cat]["total"] += 1
        if passed:
            passed_count += 1
            category_stats[cat]["passed"] += 1

        total_input_tokens += response["input_tokens"]
        total_output_tokens += response["output_tokens"]
        total_cost_usd += response["estimated_cost_usd"]

        results.append({
            "id": case["id"],
            "category": cat,
            "query": case["query"],
            "expected_status": case["expected_status"],
            "actual_status": response["status"],
            "assistant_reply": response["answer"],
            "passed": passed,
            "score": 1 if passed else 0,
            "tokens_used": response["total_tokens"],
            "estimated_cost_usd": response["estimated_cost_usd"]
        })

    total_cases = len(eval_cases)
    accuracy = round((passed_count / total_cases) * 100, 2)

    report = {
        "summary": {
            "total_cases": total_cases,
            "passed": passed_count,
            "failed": total_cases - passed_count,
            "accuracy_percent": accuracy,
            "category_breakdown": category_stats,
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "total_tokens": total_input_tokens + total_output_tokens,
            "total_estimated_cost_usd": round(total_cost_usd, 8)
        },
        "detailed_results": results
    }

    with open("eval_results.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("=== EVALUATION SUMMARY ===")
    print(f"Overall Score : {passed_count}/{total_cases} ({accuracy}%)")
    for cat, stats in category_stats.items():
        print(f"  - {cat:<10}: {stats['passed']}/{stats['total']}")
    print(f"Total Tokens  : {total_input_tokens + total_output_tokens} (Input: {total_input_tokens}, Output: {total_output_tokens})")
    print(f"Estimated Cost: ${total_cost_usd:.8f}")
    print("\nSaved full scored report to 'eval_results.json'.")

if __name__ == "__main__":
    run_evaluation()
