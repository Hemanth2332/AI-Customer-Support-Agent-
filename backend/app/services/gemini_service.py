from __future__ import annotations

import json
import logging
import re
from typing import Any

from google import genai
from google.genai import types

from app.config import get_settings

logger = logging.getLogger(__name__)


class GeminiService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.enabled = bool(self.settings.gemini_api_key)
        self.client = (
            genai.Client(api_key=self.settings.gemini_api_key) if self.settings.gemini_api_key else None
        )

    def _extract_json(self, raw_text: str) -> dict[str, Any]:
        match = re.search(r"\{.*\}", raw_text, re.DOTALL)
        if not match:
            return {}
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return {}

    def choose_action(self, prompt: str, fallback: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        if not self.enabled or self.client is None:
            logger.info("Gemini disabled for choose_action; using fallback")
            return fallback, {
                "enabled": False,
                "used_fallback": True,
                "reason": "gemini_disabled",
                "model_name": self.settings.model_name,
            }

        try:
            logger.info("Calling Gemini model for choose_action with model=%s", self.settings.model_name)
            response = self.client.models.generate_content(
                model=self.settings.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.1),
            )
            text = response.text or ""
            parsed = self._extract_json(text)
            if not parsed:
                logger.warning("Gemini choose_action response did not contain valid JSON; using fallback")
            used_fallback = not bool(parsed)
            return parsed or fallback, {
                "enabled": True,
                "used_fallback": used_fallback,
                "reason": "invalid_json" if used_fallback else "model_response",
                "model_name": self.settings.model_name,
                "raw_preview": text[:240],
            }
        except Exception as exc:
            logger.exception("Gemini choose_action failed; using fallback: %s", exc)
            return fallback, {
                "enabled": True,
                "used_fallback": True,
                "reason": "exception",
                "model_name": self.settings.model_name,
                "error": str(exc),
            }

    def explain_decision(self, prompt: str, fallback: str) -> tuple[str, dict[str, Any]]:
        if not self.enabled or self.client is None:
            logger.info("Gemini disabled for explain_decision; using fallback")
            return fallback, {
                "enabled": False,
                "used_fallback": True,
                "reason": "gemini_disabled",
                "model_name": self.settings.model_name,
            }

        try:
            logger.info("Calling Gemini model for explain_decision with model=%s", self.settings.model_name)
            response = self.client.models.generate_content(
                model=self.settings.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.3),
            )
            text = response.text or ""
            used_fallback = not bool(text.strip())
            return text or fallback, {
                "enabled": True,
                "used_fallback": used_fallback,
                "reason": "empty_response" if used_fallback else "model_response",
                "model_name": self.settings.model_name,
                "raw_preview": text[:240],
            }
        except Exception as exc:
            logger.exception("Gemini explain_decision failed; using fallback: %s", exc)
            return fallback, {
                "enabled": True,
                "used_fallback": True,
                "reason": "exception",
                "model_name": self.settings.model_name,
                "error": str(exc),
            }
