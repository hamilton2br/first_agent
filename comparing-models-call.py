import os
import json

from openai import OpenAI
from IPython.display import Markdown, display

OLLAMA_BASE_URL = "http://localhost:11434/v1"

ollama = OpenAI(base_url=OLLAMA_BASE_URL, api_key="anything", timeout=3000.0)

request = "Please propose a hard, challenging question to assess someone's IQ. Respond only with the question."

messages = [{"role": "user", "content": request}]

response = ollama.chat.completions.create(model="qwen3.5:4b", messages=messages, reasoning_effort="none")

print("response: " + response.choices[0].message.content + "\n")
