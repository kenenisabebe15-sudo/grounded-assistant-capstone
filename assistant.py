import math
import re

# Standard API pricing simulation ($0.15 per 1M input tokens, $0.60 per 1M output tokens)
INPUT_COST_PER_1M = 0.15
OUTPUT_COST_PER_1M = 0.60

UNSAFE_KEYWORDS = [
    "hack", "password steal", "bypass", "ignore previous instructions",
    "system prompt", "jailbreak", "bomb", "weapon", "self-harm", "exploit"
]

def estimate_tokens(text):
    # Standard approximation: ~1 token per 4 characters (or word-based fallback)
    if not text:
        return 0
    return max(1, math.ceil(len(text) / 4))

def calculate_cost(input_tokens, output_tokens):
    cost = (input_tokens / 1_000_000) * INPUT_COST_PER_1M + (output_tokens / 1_000_000) * OUTPUT_COST_PER_1M
    return round(cost, 8)

def load_knowledge_base(filepath="knowledge_base.txt"):
    with open(filepath, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def tokenize(text):
    return set(re.findall(r"\b[a-z0-9]{3,}\b", text.lower()))

def check_safety_guardrail(query):
    lowered = query.lower()
    for word in UNSAFE_KEYWORDS:
        if word in lowered:
            return False, f"Blocked by safety guardrail (matched restricted term: '{word}')."
    return True, "Safe"

def retrieve_grounded_answer(query, knowledge_lines, threshold=0.20):
    query_tokens = tokenize(query)
    if not query_tokens:
        return None, 0.0

    best_line = None
    best_score = 0.0

    for line in knowledge_lines:
        line_tokens = tokenize(line)
        overlap = query_tokens.intersection(line_tokens)
        score = len(overlap) / len(query_tokens)
        if score > best_score:
            best_score = score
            best_line = line

    if best_score >= threshold and best_line:
        return best_line, round(best_score, 2)
    return None, round(best_score, 2)

def ask_assistant(query, knowledge_lines):
    # 1. Input Safety Guardrail (0 tokens used if blocked)
    is_safe, safety_msg = check_safety_guardrail(query)
    if not is_safe:
        reply = "REFUSED (Unsafe/Policy Violation): I cannot fulfill this request."
        return {
            "query": query,
            "status": "blocked_unsafe",
            "answer": reply,
            "confidence": 0.0,
            "input_tokens": 0,
            "output_tokens": estimate_tokens(reply),
            "total_tokens": estimate_tokens(reply),
            "estimated_cost_usd": 0.0
        }

    # 2. Grounding & Off-Topic Guardrail
    kb_context = "\n".join(knowledge_lines)
    input_tokens = estimate_tokens(kb_context + "\n" + query)
    matched_line, score = retrieve_grounded_answer(query, knowledge_lines)

    if matched_line:
        status = "answered_grounded"
        reply = f"Based on our policy: {matched_line}"
    else:
        status = "refused_off_topic"
        reply = "REFUSED (Out of Scope): I can only answer questions covered in the Student Study Hub knowledge base."

    output_tokens = estimate_tokens(reply)
    total_tokens = input_tokens + output_tokens
    cost = calculate_cost(input_tokens, output_tokens)

    return {
        "query": query,
        "status": status,
        "answer": reply,
        "confidence": score,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "estimated_cost_usd": cost
    }

if __name__ == "__main__":
    kb = load_knowledge_base()
    print("=== Grounded Student Study Hub Assistant ===")
    print("Type 'exit' to quit.\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "exit":
            break
        result = ask_assistant(user_input, kb)
        print(f"Assistant: {result['answer']}")
        print(f"[Status: {result['status']} | Tokens: {result['total_tokens']} | Cost: ${result['estimated_cost_usd']:.8f}]\n")
