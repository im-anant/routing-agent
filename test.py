from openai import OpenAI
import os

client = OpenAI(
    api_key="fw_H4eZsC7yTzy5Nbx58MmCBV",
    base_url="https://api.fireworks.ai/inference/v1"
)

response = client.chat.completions.create(
    model="accounts/fireworks/models/glm-5p2",
    messages=[{"role": "user", "content": "Say hello in Spanish"}]
)

print(response.choices[0].message.content)