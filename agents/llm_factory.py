import os
import time
from abc import ABC, abstractmethod

from dotenv import load_dotenv
from openai import OpenAI

from agents.base import LLMResponse

load_dotenv()


class BaseLLM(ABC):
    @abstractmethod
    def generate(
        self,
        model: str,
        system_prompt: str,
        messages: list[dict],
        temperature: float,
        max_tokens: int,
    ) -> LLMResponse:
        pass


class OpenRouterLLM(BaseLLM):
    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
        )

    def generate(
        self,
        model: str,
        system_prompt: str,
        messages: list[dict],
        temperature: float,
        max_tokens: int,
    ) -> LLMResponse:
        start = time.time()
        response = self.client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system_prompt}, *messages],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        latency = time.time() - start
        usage = response.usage
        return LLMResponse(
            content=response.choices[0].message.content or "",
            model=response.model,
            provider="openrouter",
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            total_tokens=usage.total_tokens if usage else 0,
            latency=round(latency, 3),
        )


class OpenAILLM(BaseLLM):
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError("OPENAI_API_KEY is not set in .env")
        self.client = OpenAI(api_key=api_key)

    def generate(
        self,
        model: str,
        system_prompt: str,
        messages: list[dict],
        temperature: float,
        max_tokens: int,
    ) -> LLMResponse:
        start = time.time()
        response = self.client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system_prompt}, *messages],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        latency = time.time() - start
        usage = response.usage
        return LLMResponse(
            content=response.choices[0].message.content or "",
            model=response.model,
            provider="openai",
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            total_tokens=usage.total_tokens if usage else 0,
            latency=round(latency, 3),
        )


class GeminiLLM(BaseLLM):
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise EnvironmentError("GEMINI_API_KEY is not set in .env")
        try:
            from google import genai
            from google.genai import types as genai_types
            self._genai = genai
            self._types = genai_types
            self.client = genai.Client(api_key=api_key)
        except ImportError:
            raise ImportError("Run: uv add google-genai")

    def generate(
        self,
        model: str,
        system_prompt: str,
        messages: list[dict],
        temperature: float,
        max_tokens: int,
    ) -> LLMResponse:
        types = self._types

        # Build conversation contents from messages
        contents = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part(text=msg["content"])],
                )
            )

        # thinking_budget=0 disables thinking mode on Gemini 2.5+ models.
        # Without this, thinking tokens consume most of max_output_tokens, leaving
        # only a handful of tokens for the actual reply (visible truncation).
        # Non-thinking models silently ignore this field.
        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=temperature,
            max_output_tokens=max_tokens,
            thinking_config=types.ThinkingConfig(thinking_budget=0),
        )

        start = time.time()
        response = self.client.models.generate_content(
            model=model,
            contents=contents,
            config=config,
        )
        latency = time.time() - start

        usage = response.usage_metadata
        return LLMResponse(
            content=response.text or "",
            model=model,
            provider="gemini",
            prompt_tokens=usage.prompt_token_count if usage else 0,
            completion_tokens=usage.candidates_token_count if usage else 0,
            total_tokens=usage.total_token_count if usage else 0,
            latency=round(latency, 3),
        )


class LLMFactory:
    @staticmethod
    def create(provider: str) -> BaseLLM:
        if provider == "openrouter":
            return OpenRouterLLM()
        if provider == "gemini":
            return GeminiLLM()
        if provider == "openai":
            return OpenAILLM()
        raise ValueError(f"Unknown provider: {provider}")
