from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

print("API KEY :", repr(os.getenv("OPENROUTER_API_KEY")))
print("BASE URL:", repr(os.getenv("OPENROUTER_BASE_URL")))

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url=os.getenv("OPENROUTER_BASE_URL"),
)

MODEL = "openrouter/free"
MODEL = "qwen/qwen3-32b:free"
MODEL = "meta-llama/llama-3.2-3b-instruct:free"

# MODEL = "deepseek/deepseek-r1-0528:free"

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {
            "role": "user",
            "content": "Say hello."
        }
    ]
)

print(response.choices[0].message.content)