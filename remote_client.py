from openai import OpenAI
from dotenv import load_dotenv
import os
import time

load_dotenv()

FIREWORKS_API_KEY = os.getenv("FIREWORKS_API_KEY")

client = OpenAI(
    api_key=FIREWORKS_API_KEY,
    base_url="https://api.fireworks.ai/inference/v1"
)


def call_with_retry(model, prompt, max_retries=5):
    """
    Calls the model, and if we hit a rate limit (429), waits and
    tries again instead of crashing. Waits longer each time it fails.
    """
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}]
            )
            return response
        except Exception as e:
            if "429" in str(e) or "RATE_LIMIT" in str(e):
                wait_time = 5 * (attempt + 1)
                print(f"  Rate limited, waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise
    raise Exception("Max retries exceeded")


def ask_remote_model(prompt, model="accounts/fireworks/models/glm-5p2"):
    response = call_with_retry(model, prompt)
    answer = response.choices[0].message.content
    tokens_used = response.usage.total_tokens

    return {
        "answer": answer,
        "tokens_used": tokens_used,
        "model": model
    }


if __name__ == "__main__":
    result = ask_remote_model("What is the capital of France?")
    print("Answer:", result["answer"])
    print("Tokens used:", result["tokens_used"])