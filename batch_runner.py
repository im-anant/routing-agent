import time
from router import route_task
from validation_set import validation_set
from cost_tracker import write_summary

def run_validation():
    print(f"Running {len(validation_set)} validation tasks...\n")

    for item in validation_set:
        result = route_task(
            prompt=item["prompt"],
            task_id=item["task_id"],
            expected_answer=item["expected"]
        )
        status = "LOCAL" if result["route"] == "local" else f"REMOTE ({result['tokens_used']} tokens)"
        correct_marker = "?" if result["correct"] is None else ("✓" if result["correct"] else "✗")
        print(f"[{item['task_id']}] {status} | correct: {correct_marker} | {item['prompt'][:50]}")
        time.sleep(1)

    print("\n--- Summary ---")
    write_summary()


if __name__ == "__main__":
    run_validation()