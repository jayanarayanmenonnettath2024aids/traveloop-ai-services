"""
Traveloop Adaptive Intelligence Engine
utils/ai_client.py

Abstract AI provider layer.
Supports OpenAI, Google Gemini, and OpenRouter (free models) with a unified interface.
Switch providers by changing AI_PROVIDER in .env — zero code changes needed.

OpenRouter (FREE):
    Sign up at https://openrouter.ai and get a free API key.
    Set AI_PROVIDER=openrouter and OPENROUTER_API_KEY=sk-or-...
    Free models: meta-llama/llama-3.3-70b-instruct:free, mistralai/mistral-7b-instruct:free

Integration Note:
    If the main Traveloop backend already calls an AI provider,
    point this client to the same API key; they will not conflict.
"""

import json
import asyncio
from typing import Any, Dict, Optional

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from app.config.settings import settings
from app.utils.logger import get_logger
from app.constants.constants import AI_PROVIDER_OPENAI, AI_PROVIDER_GEMINI, AI_PROVIDER_OPENROUTER

logger = get_logger(__name__)


# ── OpenAI client (lazy import) ───────────────────────────────
def _get_openai_client():
    try:
        from openai import AsyncOpenAI
        return AsyncOpenAI(
            api_key=settings.openai_api_key,
            timeout=settings.ai_timeout_seconds,
            max_retries=0,  # We handle retries via tenacity
        )
    except ImportError:
        raise ImportError("openai package not installed. Run: pip install openai")


# ── OpenRouter client (lazy import) ──────────────────────────
# OpenRouter is OpenAI-API-compatible — same SDK, different base_url + key.
def _get_openrouter_client():
    try:
        from openai import AsyncOpenAI
        return AsyncOpenAI(
            api_key=settings.openrouter_api_key,
            base_url="https://openrouter.ai/api/v1",
            timeout=settings.ai_timeout_seconds,
            max_retries=0,
            default_headers={
                "HTTP-Referer": "https://traveloop.ai",   # Optional: shown on openrouter.ai dashboard
                "X-Title": "Traveloop AI Engine",          # Optional: shown on openrouter.ai dashboard
            },
        )
    except ImportError:
        raise ImportError("openai package not installed. Run: pip install openai")


# ── Gemini client (lazy import) ───────────────────────────────
def _get_gemini_model():
    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.gemini_api_key)
        return genai.GenerativeModel(settings.gemini_model)
    except ImportError:
        raise ImportError(
            "google-generativeai not installed. Run: pip install google-generativeai"
        )


# ── Unified AI Client ─────────────────────────────────────────
class AIClient:
    """
    Provider-agnostic AI client.

    Usage:
        from app.utils.ai_client import ai_client
        response = await ai_client.generate(prompt="...", system="...")
    """

    def __init__(self):
        self.provider = settings.ai_provider.lower()
        logger.info(f"AI client initialized", extra={"provider": self.provider})

    @retry(
        stop=stop_after_attempt(settings.ai_max_retries),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((TimeoutError, ConnectionError)),
        reraise=True,
    )
    async def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        expect_json: bool = True,
    ) -> str:
        """
        Send a prompt to the configured AI provider and return the raw text response.

        Args:
            prompt:      The user prompt / instruction.
            system:      Optional system message (role/context).
            temperature: Override the default temperature.
            max_tokens:  Override the default max output tokens.
            expect_json: If True, instructs the model to return valid JSON.

        Returns:
            Raw string response from the AI model.

        Raises:
            ValueError: If provider is unsupported.
            RuntimeError: If the AI call fails after all retries.
        """
        temp = temperature if temperature is not None else settings.ai_temperature
        tokens = max_tokens if max_tokens is not None else settings.ai_max_tokens

        if expect_json:
            json_instruction = (
                "\n\nIMPORTANT: Your response MUST be valid JSON only. "
                "Do NOT include markdown code fences, comments, or any text outside the JSON object."
            )
            prompt = prompt + json_instruction

        logger.info(
            "Sending AI request",
            extra={"provider": self.provider, "expect_json": expect_json},
        )

        if self.provider == AI_PROVIDER_OPENAI:
            return await self._call_openai(prompt, system, temp, tokens)
        elif self.provider == AI_PROVIDER_GEMINI:
            return await self._call_gemini(prompt, system, temp, tokens)
        elif self.provider == AI_PROVIDER_OPENROUTER:
            return await self._call_openrouter(prompt, system, temp, tokens)
        else:
            raise ValueError(
                f"Unsupported AI provider: '{self.provider}'. "
                f"Set AI_PROVIDER to 'openai', 'gemini', or 'openrouter'."
            )

    async def _call_openai(
        self,
        prompt: str,
        system: Optional[str],
        temperature: float,
        max_tokens: int,
    ) -> str:
        """Internal OpenAI call."""
        client = _get_openai_client()
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or ""
        logger.info(
            "OpenAI response received",
            extra={
                "tokens_used": response.usage.total_tokens if response.usage else None,
            },
        )
        return content.strip()

    async def _call_openrouter(
        self,
        prompt: str,
        system: Optional[str],
        temperature: float,
        max_tokens: int,
    ) -> str:
        """
        Internal OpenRouter call.
        Uses the OpenAI SDK pointed at openrouter.ai/api/v1.

        Note: Free models (e.g. llama-3.3-70b-instruct:free) do NOT support
        response_format=json_object, so we skip that and rely on prompt
        instructions + parsers.py JSON recovery instead.
        """
        client = _get_openrouter_client()
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        # Free models don't support json_object response_format — use text mode
        response = await client.chat.completions.create(
            model=settings.openrouter_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            # Do NOT pass response_format here — not supported by free models
        )
        content = response.choices[0].message.content or ""
        logger.info(
            "OpenRouter response received",
            extra={
                "model": settings.openrouter_model,
                "tokens_used": response.usage.total_tokens if response.usage else None,
            },
        )
        return content.strip()

    async def _call_gemini(
        self,
        prompt: str,
        system: Optional[str],
        temperature: float,
        max_tokens: int,
    ) -> str:
        """Internal Gemini call."""
        import google.generativeai as genai
        from google.generativeai.types import GenerationConfig

        model = _get_gemini_model()
        full_prompt = f"{system}\n\n{prompt}" if system else prompt

        config = GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: model.generate_content(full_prompt, generation_config=config),
        )
        content = response.text or ""
        logger.info("Gemini response received")
        return content.strip()

    async def generate_structured(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Generate and automatically parse JSON from the AI response.

        Returns:
            Parsed dictionary.

        Raises:
            ValueError: If the response is not valid JSON.
        """
        raw = await self.generate(
            prompt=prompt,
            system=system,
            temperature=temperature,
            max_tokens=max_tokens,
            expect_json=True,
        )
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            logger.error(
                "Failed to parse AI JSON response",
                extra={"raw_preview": raw[:300], "error": str(exc)},
            )
            raise ValueError(
                f"AI response was not valid JSON. Preview: {raw[:200]}"
            ) from exc


# ── Singleton ─────────────────────────────────────────────────
# Import this everywhere:
#   from app.utils.ai_client import ai_client
ai_client = AIClient()
