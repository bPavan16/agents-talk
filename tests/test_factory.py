from agents.llm_factory import LLMFactory

llm = LLMFactory.create("openrouter")

response = llm.generate(
    model="openrouter/free",
    system_prompt="You are helpful.",
    messages=[
        {
            "role": "user",
            "content": "Say hello."
        }
    ],
    temperature=0.7,
    max_tokens=100,
)

print(response)