from local_model import ask_local_model
from remote_client import ask_remote_model
from cost_tracker import log_task
from evaluator import check_correct

# Common words that don't carry real meaning for comparison.
# Includes hedging/disclaimer language that shows up regardless
# of whether the model actually knows the answer.
FILLER_WORDS = {
    "i", "a", "an", "the", "is", "are", "was", "were", "be", "been",
    "and", "or", "but", "if", "of", "to", "in", "on", "for", "with",
    "this", "that", "it", "as", "at", "by", "from", "your", "you",
    "can", "cannot", "will", "would", "could", "should", "may", "might",
    "not", "no", "so", "such", "than", "then", "there", "their",
    "am", "an", "ai", "advisor", "disclaimer", "professional", "always",
    "generally", "consider", "recommend", "please", "note", "however"
}


def strip_filler(text):
    """
    Removes common/hedging words, keeping only substantive terms
    (proper nouns, specific facts, numbers, key content words).
    """
    words = text.lower().replace(".", "").replace(",", "").split()
    return set(w for w in words if w not in FILLER_WORDS and len(w) > 2)


def answers_agree(answer1, answer2):
    words1 = strip_filler(answer1)
    words2 = strip_filler(answer2)

    if not words1 or not words2:
        return False

    overlap = words1.intersection(words2)
    smaller_set_size = min(len(words1), len(words2))

    agreement_ratio = len(overlap) / smaller_set_size

    # Require BOTH a strong ratio AND a meaningful absolute overlap,
    # so small leftover word sets can't "agree" by coincidence.
    return agreement_ratio > 0.5 and len(overlap) >= 3


def route_task(prompt, task_id="unnamed", expected_answer=None):
    first_try = ask_local_model(prompt)
    second_try = ask_local_model(prompt)

    if answers_agree(first_try["answer"], second_try["answer"]):
        result = {
            "route": "local",
            "answer": first_try["answer"],
            "tokens_used": 0,
            "escalated": False
        }
    else:
        remote_result = ask_remote_model(prompt)
        result = {
            "route": "remote",
            "answer": remote_result["answer"],
            "tokens_used": remote_result["tokens_used"],
            "escalated": True
        }

    correct = check_correct(result["answer"], expected_answer)

    log_task(
        task_id=task_id,
        route=result["route"],
        answer=result["answer"],
        tokens_used=result["tokens_used"],
        escalated=result["escalated"],
        correct=correct
    )

    result["correct"] = correct
    return result


if __name__ == "__main__":
    result = route_task(
        "What is the capital of Japan?",
        task_id="task_001",
        expected_answer="Tokyo"
    )
    print(result)