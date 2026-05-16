from __future__ import annotations

import requests
from requests.exceptions import RequestException, Timeout

from app.config import get_settings
from app.logger import logger
from app.prompts import HEALTH_SUMMARY_PROMPT


class OllamaEngine:
    def __init__(self):
        self.settings = get_settings()

    def _build_payload(self, prompt: str, stream: bool = False, num_predict: int | None = None) -> dict:
        predict_limit = num_predict if num_predict is not None else self.settings.OLLAMA_NUM_PREDICT
        return {
            "model": self.settings.MODEL,
            "prompt": prompt,
            "stream": stream,
            "options": {
                "num_predict": predict_limit,
                "temperature": 0.3,
            },
        }

    def generate(self, prompt: str, stream: bool = False, num_predict: int | None = None) -> str:
        payload = self._build_payload(prompt, stream=stream, num_predict=num_predict)
        timeout = self.settings.OLLAMA_TIMEOUT

        try:
            logger.info(
                "Ollama request model=%s prompt_chars=%d timeout=%ds num_predict=%d",
                self.settings.MODEL,
                len(prompt),
                timeout,
                payload["options"]["num_predict"],
            )
            response = requests.post(
                self.settings.OLLAMA_URL,
                json=payload,
                timeout=timeout,
            )
            response.raise_for_status()
            data = response.json()
            result = data.get("response", "")
            if not result:
                logger.warning("Ollama returned empty response")
            return result.strip()
        except Timeout as exc:
            logger.error("Ollama timed out after %ds", timeout)
            raise RuntimeError(
                f"Ollama timed out after {timeout}s. "
                "Try increasing OLLAMA_TIMEOUT in .env or use a smaller prompt. "
                "First request also loads the model and takes longer."
            ) from exc
        except RequestException as exc:
            logger.error("Ollama API request failed: %s", exc)
            raise RuntimeError(f"Ollama API error: {exc}") from exc

    def check_health(self) -> dict:
        settings = get_settings()
        try:
            response = requests.post(
                settings.OLLAMA_URL,
                json=self._build_payload(HEALTH_SUMMARY_PROMPT, stream=False, num_predict=10),
                timeout=60,
            )
            if response.status_code == 200:
                return {
                    "status": "healthy",
                    "model": settings.MODEL,
                    "url": settings.OLLAMA_URL,
                }
            return {
                "status": "unhealthy",
                "error": f"HTTP {response.status_code}",
                "model": settings.MODEL,
            }
        except RequestException as exc:
            logger.error("Ollama health check failed: %s", exc)
            return {
                "status": "unhealthy",
                "error": str(exc),
                "model": settings.MODEL,
            }
