from __future__ import annotations

import os
import random
from dataclasses import dataclass
from typing import Optional

try:
    from openai import OpenAI  # type: ignore[attr-defined]
except ImportError:  # pragma: no cover - optional dependency
    OpenAI = None  # type: ignore

try:
    from groq import Groq
except ImportError:  # pragma: no cover - optional dependency
    Groq = None  # type: ignore

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional dependency
    load_dotenv = None  # type: ignore


SYSTEM_PROMPT = (
    "You are an imaginative tabletop RPG game master. "
    "Provide vivid descriptions, compelling NPC dialogue, and dramatic stakes while respecting player agency."
)


@dataclass
class LLMResponse:
    text: str
    provider: str


class BaseLLMClient:
    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.8) -> LLMResponse:
        raise NotImplementedError


class OpenAIClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini") -> None:
        if OpenAI is None:
            raise RuntimeError("openai package not installed")
        self._client = OpenAI(api_key=api_key)
        self._model = model

    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.8) -> LLMResponse:
        system = system_prompt or SYSTEM_PROMPT
        completion = self._client.responses.create(
            model=self._model,
            input=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=temperature,
        )
        text = completion.output_text
        return LLMResponse(text=text.strip(), provider="openai")


class GroqClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str = "llama-3.1-70b-versatile") -> None:
        if Groq is None:
            raise RuntimeError("groq package not installed")
        self._client = Groq(api_key=api_key)
        self._model = model

    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.8) -> LLMResponse:
        system = system_prompt or SYSTEM_PROMPT
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=temperature,
        )
        text = response.choices[0].message.content
        return LLMResponse(text=text.strip(), provider="groq")


class StubLLMClient(BaseLLMClient):
    _SCENE_TEMPLATES = [
        "The air crackles with latent magic as {location} becomes the stage for an unexpected twist.",
        "Low torchlight paints uneasy shadows across {location}, where whispers of {threat} echo.",
        "A hush falls over {location} moments before {npc} reveals an unsettling truth.",
    ]

    _OUTCOME_TEMPLATES = [
        "{character} narrowly succeeds, turning the tide while {npc} watches in disbelief.",
        "The attempt falters, and {character} must improvise quickly as {threat} closes in.",
        "Fortune favors {character}, unlocking a new lead about {mystery}.",
    ]

    _NPCS = ["a cloaked stranger", "Captain Myria", "Archivist Len", "the spectral twins", "a wary scout"]
    _THREATS = ["looming betrayal", "ancient wards", "hunger of the void", "fading sigils", "distant war drums"]
    _MYSTERIES = ["the shattered sigil", "the lost heir", "the crimson archive", "the silent chorus"]
    _LOCATIONS = ["the obsidian bazaar", "an abandoned sky-dock", "the half-sunken archive", "Verdant Spire"]

    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.8) -> LLMResponse:
        if "scene" in prompt.lower():
            text = random.choice(self._SCENE_TEMPLATES).format(
                location=random.choice(self._LOCATIONS),
                threat=random.choice(self._THREATS),
                npc=random.choice(self._NPCS),
            )
        elif "outcome" in prompt.lower() or "resolve" in prompt.lower():
            text = random.choice(self._OUTCOME_TEMPLATES).format(
                character=self._extract_character(prompt),
                npc=random.choice(self._NPCS),
                threat=random.choice(self._THREATS),
                mystery=random.choice(self._MYSTERIES),
            )
        else:
            text = (
                "The story advances with renewed tension as the party senses unseen forces shifting around them."
            )
        return LLMResponse(text=text, provider="stub")

    @staticmethod
    def _extract_character(prompt: str) -> str:
        for token in prompt.split():
            if token.istitle():
                return token
        return "the hero"


def build_llm_client() -> BaseLLMClient:
    if load_dotenv is not None:
        load_dotenv()
    groq_key = os.environ.get("GROQ_API_KEY")
    if groq_key:
        try:
            return GroqClient(api_key=groq_key)
        except Exception:
            pass
    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key:
        try:
            return OpenAIClient(api_key=api_key)
        except Exception:
            pass
    return StubLLMClient()
