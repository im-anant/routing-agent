from remote_client import client, call_with_retry

def ask_local_model(prompt, model="accounts/fireworks/models/glm-5p2"):
    response = call_with_retry(model, prompt)
    answer = response.choices[0].message.content

    return {
        "answer": answer,
        "tokens_used": 0,
        "model": model + " (simulated local)"
    }


if __name__ == "__main__":
    result = ask_local_model("What is 2 + 2?")
    print("Answer:", result["answer"])