import json
import os
from datetime import datetime, timezone

LOG_FILE = "logs.jsonl"


def log_task(task_id, route, answer, tokens_used, escalated, correct=None):
    """
    Appends one line to logs.jsonl for this task.
    Using JSONL (one JSON object per line) means we can keep adding
    tasks without ever needing to rewrite the whole file.
    """
    record = {
        "task_id": task_id,
        "route": route,
        "answer": answer,
        "tokens_used": tokens_used,
        "escalated": escalated,
        "correct": correct,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(record) + "\n")

    return record


def write_summary():
    """
    Reads every line in logs.jsonl and computes aggregate stats.
    Run this after processing a batch of tasks.
    """
    if not os.path.exists(LOG_FILE):
        print("No logs yet.")
        return

    records = []
    with open(LOG_FILE, "r") as f:
        for line in f:
            records.append(json.loads(line))

    total = len(records)
    escalated_count = sum(1 for r in records if r["escalated"])
    total_tokens = sum(r["tokens_used"] for r in records)

    graded = [r for r in records if r["correct"] is not None]
    accuracy = (sum(1 for r in graded if r["correct"]) / len(graded)) if graded else None

    summary = {
        "total_tasks": total,
        "escalation_rate": escalated_count / total if total else 0,
        "total_tokens_used": total_tokens,
        "accuracy": accuracy,
        "graded_tasks": len(graded)
    }

    with open("summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    write_summary()
    